/**
 * DocuSign Tool - DocuSign eSignature API wrapper
 * Handles document signing and envelope management
 */

import axios, { AxiosInstance } from 'axios';

export interface Signer {
  email: string;
  name: string;
  recipientId: string;
  routingOrder?: string;
}

export interface Document {
  documentBase64: string;
  documentId: string;
  fileExtension: string;
  name: string;
}

export interface EnvelopeRequest {
  documents: Document[];
  signers: Signer[];
  emailSubject: string;
  status?: 'sent' | 'created';
}

export interface EnvelopeResponse {
  envelopeId: string;
  status: string;
  statusDateTime: string;
}

class DocuSignTool {
  private client: AxiosInstance;
  private accessToken: string;
  private accountId: string;
  private baseUrl: string;

  constructor() {
    this.accessToken = process.env.DOCUSIGN_ACCESS_TOKEN || '';
    this.accountId = process.env.DOCUSIGN_ACCOUNT_ID || '';
    this.baseUrl =
      process.env.DOCUSIGN_BASE_URL || 'https://demo.docusign.net/restapi';

    if (!this.accessToken) {
      throw new Error('DOCUSIGN_ACCESS_TOKEN environment variable is required');
    }

    if (!this.accountId) {
      throw new Error('DOCUSIGN_ACCOUNT_ID environment variable is required');
    }

    this.client = axios.create({
      baseURL: `${this.baseUrl}/v2.1/accounts/${this.accountId}`,
      headers: {
        Authorization: `Bearer ${this.accessToken}`,
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Create and send an envelope for signing
   */
  async createEnvelope(
    request: EnvelopeRequest
  ): Promise<EnvelopeResponse> {
    try {
      const envelope = {
        emailSubject: request.emailSubject,
        documents: request.documents,
        recipients: {
          signers: request.signers,
        },
        status: request.status || 'sent',
      };

      const response = await this.client.post('/envelopes', envelope);

      return {
        envelopeId: response.data.envelopeId,
        status: response.data.status,
        statusDateTime: response.data.statusDateTime,
      };
    } catch (error) {
      console.error('Error creating envelope:', error);
      throw error;
    }
  }

  /**
   * Get envelope status
   */
  async getEnvelopeStatus(envelopeId: string): Promise<any> {
    try {
      const response = await this.client.get(`/envelopes/${envelopeId}`);
      return response.data;
    } catch (error) {
      console.error('Error getting envelope status:', error);
      throw error;
    }
  }

  /**
   * Get envelope documents
   */
  async getEnvelopeDocuments(envelopeId: string): Promise<any> {
    try {
      const response = await this.client.get(
        `/envelopes/${envelopeId}/documents`
      );
      return response.data.envelopeDocuments;
    } catch (error) {
      console.error('Error getting envelope documents:', error);
      throw error;
    }
  }

  /**
   * Download a signed document
   */
  async downloadDocument(
    envelopeId: string,
    documentId: string
  ): Promise<Buffer> {
    try {
      const response = await this.client.get(
        `/envelopes/${envelopeId}/documents/${documentId}`,
        {
          responseType: 'arraybuffer',
        }
      );
      return Buffer.from(response.data);
    } catch (error) {
      console.error('Error downloading document:', error);
      throw error;
    }
  }

  /**
   * Void an envelope
   */
  async voidEnvelope(envelopeId: string, reason: string): Promise<void> {
    try {
      await this.client.put(`/envelopes/${envelopeId}`, {
        status: 'voided',
        voidedReason: reason,
      });
    } catch (error) {
      console.error('Error voiding envelope:', error);
      throw error;
    }
  }

  /**
   * Get recipient view URL (embedded signing)
   */
  async getRecipientView(
    envelopeId: string,
    signer: Signer,
    returnUrl: string
  ): Promise<string> {
    try {
      const response = await this.client.post(
        `/envelopes/${envelopeId}/views/recipient`,
        {
          returnUrl,
          authenticationMethod: 'none',
          email: signer.email,
          userName: signer.name,
          clientUserId: signer.recipientId,
        }
      );
      return response.data.url;
    } catch (error) {
      console.error('Error getting recipient view:', error);
      throw error;
    }
  }

  /**
   * List envelopes
   */
  async listEnvelopes(
    fromDate?: string,
    status?: string
  ): Promise<any[]> {
    try {
      const params: any = {};

      if (fromDate) {
        params.from_date = fromDate;
      }
      if (status) {
        params.status = status;
      }

      const response = await this.client.get('/envelopes', { params });
      return response.data.envelopes;
    } catch (error) {
      console.error('Error listing envelopes:', error);
      throw error;
    }
  }
}

export const docuSignTool = new DocuSignTool();
