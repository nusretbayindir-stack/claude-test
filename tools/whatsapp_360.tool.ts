/**
 * WhatsApp 360 Tool - WhatsApp messaging via 360dialog API
 * Handles sending WhatsApp messages through 360dialog platform
 */

import axios, { AxiosInstance } from 'axios';

export interface WhatsAppMessage {
  to: string; // Phone number in international format
  type: 'text' | 'template' | 'image' | 'document';
  text?: string;
  template?: {
    name: string;
    language: string;
    components?: any[];
  };
  image?: {
    url: string;
    caption?: string;
  };
  document?: {
    url: string;
    filename: string;
    caption?: string;
  };
}

export interface WhatsAppResponse {
  messageId: string;
  status: string;
}

class WhatsApp360Tool {
  private client: AxiosInstance;
  private apiKey: string;
  private phoneNumberId: string;

  constructor() {
    this.apiKey = process.env.WHATSAPP_360_API_KEY || '';
    this.phoneNumberId = process.env.WHATSAPP_360_PHONE_NUMBER_ID || '';

    if (!this.apiKey) {
      throw new Error('WHATSAPP_360_API_KEY environment variable is required');
    }

    if (!this.phoneNumberId) {
      throw new Error(
        'WHATSAPP_360_PHONE_NUMBER_ID environment variable is required'
      );
    }

    this.client = axios.create({
      baseURL: 'https://waba.360dialog.io/v1',
      headers: {
        'D360-API-KEY': this.apiKey,
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Send a WhatsApp message
   */
  async sendMessage(message: WhatsAppMessage): Promise<WhatsAppResponse> {
    try {
      const payload: any = {
        to: message.to,
        type: message.type,
      };

      switch (message.type) {
        case 'text':
          payload.text = { body: message.text };
          break;
        case 'template':
          payload.template = message.template;
          break;
        case 'image':
          payload.image = message.image;
          break;
        case 'document':
          payload.document = message.document;
          break;
      }

      const response = await this.client.post(
        `/messages`,
        payload
      );

      return {
        messageId: response.data.messages[0].id,
        status: 'sent',
      };
    } catch (error) {
      console.error('Error sending WhatsApp message:', error);
      throw error;
    }
  }

  /**
   * Send a simple text message
   */
  async sendTextMessage(to: string, text: string): Promise<WhatsAppResponse> {
    return this.sendMessage({
      to,
      type: 'text',
      text,
    });
  }

  /**
   * Send a template message
   */
  async sendTemplateMessage(
    to: string,
    templateName: string,
    language: string = 'en',
    components?: any[]
  ): Promise<WhatsAppResponse> {
    return this.sendMessage({
      to,
      type: 'template',
      template: {
        name: templateName,
        language,
        components,
      },
    });
  }

  /**
   * Send an image message
   */
  async sendImageMessage(
    to: string,
    imageUrl: string,
    caption?: string
  ): Promise<WhatsAppResponse> {
    return this.sendMessage({
      to,
      type: 'image',
      image: {
        url: imageUrl,
        caption,
      },
    });
  }

  /**
   * Send a document message
   */
  async sendDocumentMessage(
    to: string,
    documentUrl: string,
    filename: string,
    caption?: string
  ): Promise<WhatsAppResponse> {
    return this.sendMessage({
      to,
      type: 'document',
      document: {
        url: documentUrl,
        filename,
        caption,
      },
    });
  }
}

export const whatsApp360Tool = new WhatsApp360Tool();
