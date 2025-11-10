/**
 * LLM Wrapper Tool
 *
 * Provides a unified interface for calling Claude API via Anthropic SDK
 */

import Anthropic from "@anthropic-ai/sdk";

interface LLMConfig {
  apiKey?: string;
  model?: string;
  maxTokens?: number;
  temperature?: number;
}

interface GenerateParams {
  system: string;
  prompt: string;
  maxTokens?: number;
  temperature?: number;
}

interface GenerateResponse {
  text: string;
  model: string;
  usage?: {
    inputTokens: number;
    outputTokens: number;
  };
  stopReason?: string;
}

class LLMTool {
  private client: Anthropic;
  private config: LLMConfig;

  constructor(config: LLMConfig = {}) {
    this.config = {
      apiKey: config.apiKey || process.env.ANTHROPIC_API_KEY,
      model: config.model || "claude-sonnet-4-5-20250929",
      maxTokens: config.maxTokens || 1024,
      temperature: config.temperature || 1.0
    };

    if (!this.config.apiKey) {
      throw new Error(
        "ANTHROPIC_API_KEY gerekli. Lütfen ortam değişkeninde tanımlayın veya config'e ekleyin."
      );
    }

    this.client = new Anthropic({
      apiKey: this.config.apiKey
    });
  }

  /**
   * Generates text using Claude API
   * @param params - Generation parameters (system prompt, user prompt, etc.)
   * @returns Generated text and metadata
   */
  async generate(params: GenerateParams): Promise<GenerateResponse> {
    try {
      const response = await this.client.messages.create({
        model: this.config.model!,
        max_tokens: params.maxTokens || this.config.maxTokens!,
        temperature: params.temperature ?? this.config.temperature,
        system: params.system,
        messages: [
          {
            role: "user",
            content: params.prompt
          }
        ]
      });

      // Extract text from response
      const textContent = response.content.find(block => block.type === "text");
      const text = textContent && textContent.type === "text" ? textContent.text : "";

      return {
        text,
        model: response.model,
        usage: {
          inputTokens: response.usage.input_tokens,
          outputTokens: response.usage.output_tokens
        },
        stopReason: response.stop_reason || undefined
      };
    } catch (error) {
      if (error instanceof Error) {
        throw new Error(`Claude API çağrısı başarısız: ${error.message}`);
      }
      throw error;
    }
  }

  /**
   * Generates text with streaming support (future enhancement)
   * @param params - Generation parameters
   * @returns Async iterator of text chunks
   */
  async *generateStream(params: GenerateParams): AsyncGenerator<string> {
    try {
      const stream = await this.client.messages.create({
        model: this.config.model!,
        max_tokens: params.maxTokens || this.config.maxTokens!,
        temperature: params.temperature ?? this.config.temperature,
        system: params.system,
        messages: [
          {
            role: "user",
            content: params.prompt
          }
        ],
        stream: true
      });

      for await (const event of stream) {
        if (
          event.type === "content_block_delta" &&
          event.delta.type === "text_delta"
        ) {
          yield event.delta.text;
        }
      }
    } catch (error) {
      if (error instanceof Error) {
        throw new Error(`Claude API streaming başarısız: ${error.message}`);
      }
      throw error;
    }
  }

  /**
   * Updates LLM configuration
   * @param config - Partial configuration to update
   */
  updateConfig(config: Partial<LLMConfig>): void {
    this.config = { ...this.config, ...config };

    if (config.apiKey) {
      this.client = new Anthropic({
        apiKey: config.apiKey
      });
    }
  }

  /**
   * Gets current configuration
   * @returns Current LLM configuration (with API key masked)
   */
  getConfig(): Omit<LLMConfig, "apiKey"> & { apiKey: string } {
    return {
      ...this.config,
      apiKey: this.config.apiKey ? "***masked***" : "not set"
    };
  }
}

// Export singleton instance
const llm = new LLMTool();

export default {
  name: "llm",
  methods: {
    generate: llm.generate.bind(llm),
    generateStream: llm.generateStream.bind(llm),
    updateConfig: llm.updateConfig.bind(llm),
    getConfig: llm.getConfig.bind(llm)
  }
};

// Also export the class for direct instantiation if needed
export { LLMTool, type LLMConfig, type GenerateParams, type GenerateResponse };
