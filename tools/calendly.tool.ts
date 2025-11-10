/**
 * Calendly Tool - Calendly API wrapper
 * Handles scheduling and event management
 */

import axios, { AxiosInstance } from 'axios';

export interface CalendlyEvent {
  uri: string;
  name: string;
  status: string;
  startTime: string;
  endTime: string;
  location?: {
    type: string;
    location?: string;
  };
  inviteesCounter?: {
    total: number;
    active: number;
    limit: number;
  };
}

export interface CalendlyInvitee {
  uri: string;
  email: string;
  name: string;
  status: string;
  timezone: string;
  event: string;
}

export interface CreateInviteeRequest {
  email: string;
  name: string;
  eventTypeUri: string;
  startTime: string;
  timezone?: string;
}

class CalendlyTool {
  private client: AxiosInstance;
  private apiKey: string;

  constructor() {
    this.apiKey = process.env.CALENDLY_API_KEY || '';

    if (!this.apiKey) {
      throw new Error('CALENDLY_API_KEY environment variable is required');
    }

    this.client = axios.create({
      baseURL: 'https://api.calendly.com',
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Get current user information
   */
  async getCurrentUser(): Promise<any> {
    try {
      const response = await this.client.get('/users/me');
      return response.data.resource;
    } catch (error) {
      console.error('Error getting current user:', error);
      throw error;
    }
  }

  /**
   * Get scheduled events
   */
  async getScheduledEvents(
    userUri?: string,
    minStartTime?: string,
    maxStartTime?: string
  ): Promise<CalendlyEvent[]> {
    try {
      const params: any = {};

      if (userUri) {
        params.user = userUri;
      }
      if (minStartTime) {
        params.min_start_time = minStartTime;
      }
      if (maxStartTime) {
        params.max_start_time = maxStartTime;
      }

      const response = await this.client.get('/scheduled_events', { params });
      return response.data.collection;
    } catch (error) {
      console.error('Error getting scheduled events:', error);
      throw error;
    }
  }

  /**
   * Get event by URI
   */
  async getEvent(eventUri: string): Promise<CalendlyEvent> {
    try {
      const response = await this.client.get(eventUri);
      return response.data.resource;
    } catch (error) {
      console.error('Error getting event:', error);
      throw error;
    }
  }

  /**
   * Get invitees for an event
   */
  async getEventInvitees(eventUri: string): Promise<CalendlyInvitee[]> {
    try {
      const response = await this.client.get(
        `${eventUri}/invitees`
      );
      return response.data.collection;
    } catch (error) {
      console.error('Error getting event invitees:', error);
      throw error;
    }
  }

  /**
   * Cancel an event
   */
  async cancelEvent(eventUri: string, reason?: string): Promise<void> {
    try {
      await this.client.post(`${eventUri}/cancellation`, {
        reason: reason || 'Cancelled by system',
      });
    } catch (error) {
      console.error('Error cancelling event:', error);
      throw error;
    }
  }

  /**
   * Get event types for the user
   */
  async getEventTypes(userUri?: string): Promise<any[]> {
    try {
      const params: any = {};

      if (userUri) {
        params.user = userUri;
      }

      const response = await this.client.get('/event_types', { params });
      return response.data.collection;
    } catch (error) {
      console.error('Error getting event types:', error);
      throw error;
    }
  }

  /**
   * Get scheduling link for an event type
   */
  getSchedulingLink(eventTypeUri: string): string {
    // Extract the slug from the URI
    const slug = eventTypeUri.split('/').pop();
    return `https://calendly.com/${slug}`;
  }
}

export const calendlyTool = new CalendlyTool();
