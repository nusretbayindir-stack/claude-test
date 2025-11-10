"""
Atomic Write Utility - Prevents file write/read race conditions

This module provides atomic file write operations using the following pattern:
1. Write to a temporary file
2. Replace the target file with rename (atomic operation)
3. Use lock files to prevent concurrent access

Usage:
    from tools.atomic_write import AtomicWriter

    writer = AtomicWriter()
    writer.write('/path/to/file.txt', 'content', encoding='utf-8')
"""

import os
import tempfile
import time
import fcntl
from pathlib import Path
from typing import Optional, Union
from contextlib import contextmanager


class LockError(Exception):
    """Raised when a lock cannot be acquired"""
    pass


class AtomicWriter:
    """
    Provides atomic file write operations with lock file support.

    Pattern:
    - Write content to temporary file
    - Use rename() to atomically replace target file
    - Lock files prevent concurrent access
    """

    def __init__(self, lock_timeout: int = 30):
        """
        Initialize AtomicWriter.

        Args:
            lock_timeout: Maximum seconds to wait for lock acquisition
        """
        self.lock_timeout = lock_timeout

    @contextmanager
    def _acquire_lock(self, file_path: Union[str, Path]):
        """
        Context manager for acquiring a file lock.

        Args:
            file_path: Path to the file to lock

        Yields:
            Lock file descriptor

        Raises:
            LockError: If lock cannot be acquired within timeout
        """
        lock_path = f"{file_path}.lock"
        lock_fd = None
        start_time = time.time()

        try:
            # Create lock file
            lock_fd = os.open(lock_path, os.O_CREAT | os.O_RDWR)

            # Try to acquire lock with timeout
            while True:
                try:
                    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except IOError:
                    if time.time() - start_time > self.lock_timeout:
                        raise LockError(
                            f"Could not acquire lock for {file_path} "
                            f"within {self.lock_timeout} seconds"
                        )
                    time.sleep(0.1)

            yield lock_fd

        finally:
            # Release lock and cleanup
            if lock_fd is not None:
                try:
                    fcntl.flock(lock_fd, fcntl.LOCK_UN)
                    os.close(lock_fd)
                except Exception:
                    pass

                # Remove lock file
                try:
                    os.unlink(lock_path)
                except Exception:
                    pass

    def write(
        self,
        file_path: Union[str, Path],
        content: Union[str, bytes],
        encoding: Optional[str] = 'utf-8',
        mode: str = 'w',
        ensure_dir: bool = True
    ) -> None:
        """
        Atomically write content to a file.

        Pattern:
        1. Acquire lock file
        2. Write to temporary file in same directory
        3. Use os.rename() to atomically replace target
        4. Release lock

        Args:
            file_path: Target file path
            content: Content to write
            encoding: Text encoding (None for binary mode)
            mode: Write mode ('w' for text, 'wb' for binary)
            ensure_dir: Create parent directory if it doesn't exist

        Raises:
            LockError: If lock cannot be acquired
            OSError: If write operation fails
        """
        file_path = Path(file_path)

        # Ensure parent directory exists
        if ensure_dir:
            file_path.parent.mkdir(parents=True, exist_ok=True)

        # Acquire lock
        with self._acquire_lock(file_path):
            # Create temporary file in same directory (for atomic rename)
            temp_fd, temp_path = tempfile.mkstemp(
                dir=file_path.parent,
                prefix=f".{file_path.name}.",
                suffix=".tmp"
            )

            try:
                # Write content to temp file
                if isinstance(content, bytes):
                    os.write(temp_fd, content)
                else:
                    os.write(temp_fd, content.encode(encoding or 'utf-8'))

                # Ensure data is written to disk
                os.fsync(temp_fd)
                os.close(temp_fd)

                # Atomically replace target file
                # os.rename() is atomic on POSIX systems
                os.rename(temp_path, file_path)

            except Exception:
                # Cleanup temp file on error
                try:
                    os.close(temp_fd)
                except Exception:
                    pass
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
                raise

    def read(
        self,
        file_path: Union[str, Path],
        encoding: Optional[str] = 'utf-8'
    ) -> Union[str, bytes]:
        """
        Safely read a file with lock protection.

        Args:
            file_path: File path to read
            encoding: Text encoding (None for binary mode)

        Returns:
            File content as string or bytes

        Raises:
            LockError: If lock cannot be acquired
            FileNotFoundError: If file doesn't exist
        """
        file_path = Path(file_path)

        with self._acquire_lock(file_path):
            if encoding:
                return file_path.read_text(encoding=encoding)
            else:
                return file_path.read_bytes()


# Global instance for convenience
atomic_writer = AtomicWriter()


# Convenience functions
def atomic_write(file_path: Union[str, Path], content: Union[str, bytes], **kwargs):
    """
    Convenience function for atomic write.

    Example:
        atomic_write('/tmp/data.json', json.dumps(data), encoding='utf-8')
    """
    return atomic_writer.write(file_path, content, **kwargs)


def atomic_read(file_path: Union[str, Path], encoding: str = 'utf-8'):
    """
    Convenience function for safe read.

    Example:
        data = atomic_read('/tmp/data.json')
    """
    return atomic_writer.read(file_path, encoding=encoding)
