/**
 * Stripe Tool - Stripe payment API wrapper
 * Handles payment processing and customer management
 */

import Stripe from 'stripe';

export interface CreateCustomerRequest {
  email: string;
  name?: string;
  phone?: string;
  metadata?: Record<string, string>;
}

export interface CreatePaymentIntentRequest {
  amount: number; // in cents
  currency: string;
  customerId?: string;
  description?: string;
  metadata?: Record<string, string>;
}

export interface CreateSubscriptionRequest {
  customerId: string;
  priceId: string;
  trialPeriodDays?: number;
  metadata?: Record<string, string>;
}

class StripeTool {
  private client: Stripe;
  private apiKey: string;

  constructor() {
    this.apiKey = process.env.STRIPE_SECRET_KEY || '';

    if (!this.apiKey) {
      throw new Error('STRIPE_SECRET_KEY environment variable is required');
    }

    this.client = new Stripe(this.apiKey, {
      apiVersion: '2024-12-18.acacia',
    });
  }

  /**
   * Create a new customer
   */
  async createCustomer(
    request: CreateCustomerRequest
  ): Promise<Stripe.Customer> {
    try {
      return await this.client.customers.create({
        email: request.email,
        name: request.name,
        phone: request.phone,
        metadata: request.metadata,
      });
    } catch (error) {
      console.error('Error creating customer:', error);
      throw error;
    }
  }

  /**
   * Get customer by ID
   */
  async getCustomer(customerId: string): Promise<Stripe.Customer> {
    try {
      return await this.client.customers.retrieve(
        customerId
      ) as Stripe.Customer;
    } catch (error) {
      console.error('Error getting customer:', error);
      throw error;
    }
  }

  /**
   * Create a payment intent
   */
  async createPaymentIntent(
    request: CreatePaymentIntentRequest
  ): Promise<Stripe.PaymentIntent> {
    try {
      return await this.client.paymentIntents.create({
        amount: request.amount,
        currency: request.currency,
        customer: request.customerId,
        description: request.description,
        metadata: request.metadata,
      });
    } catch (error) {
      console.error('Error creating payment intent:', error);
      throw error;
    }
  }

  /**
   * Get payment intent by ID
   */
  async getPaymentIntent(paymentIntentId: string): Promise<Stripe.PaymentIntent> {
    try {
      return await this.client.paymentIntents.retrieve(paymentIntentId);
    } catch (error) {
      console.error('Error getting payment intent:', error);
      throw error;
    }
  }

  /**
   * Create a subscription
   */
  async createSubscription(
    request: CreateSubscriptionRequest
  ): Promise<Stripe.Subscription> {
    try {
      return await this.client.subscriptions.create({
        customer: request.customerId,
        items: [{ price: request.priceId }],
        trial_period_days: request.trialPeriodDays,
        metadata: request.metadata,
      });
    } catch (error) {
      console.error('Error creating subscription:', error);
      throw error;
    }
  }

  /**
   * Get subscription by ID
   */
  async getSubscription(subscriptionId: string): Promise<Stripe.Subscription> {
    try {
      return await this.client.subscriptions.retrieve(subscriptionId);
    } catch (error) {
      console.error('Error getting subscription:', error);
      throw error;
    }
  }

  /**
   * Cancel a subscription
   */
  async cancelSubscription(subscriptionId: string): Promise<Stripe.Subscription> {
    try {
      return await this.client.subscriptions.cancel(subscriptionId);
    } catch (error) {
      console.error('Error cancelling subscription:', error);
      throw error;
    }
  }

  /**
   * List all customers
   */
  async listCustomers(limit: number = 10): Promise<Stripe.Customer[]> {
    try {
      const customers = await this.client.customers.list({ limit });
      return customers.data;
    } catch (error) {
      console.error('Error listing customers:', error);
      throw error;
    }
  }

  /**
   * Create a checkout session
   */
  async createCheckoutSession(
    priceId: string,
    successUrl: string,
    cancelUrl: string,
    customerId?: string
  ): Promise<Stripe.Checkout.Session> {
    try {
      return await this.client.checkout.sessions.create({
        mode: 'subscription',
        line_items: [
          {
            price: priceId,
            quantity: 1,
          },
        ],
        success_url: successUrl,
        cancel_url: cancelUrl,
        customer: customerId,
      });
    } catch (error) {
      console.error('Error creating checkout session:', error);
      throw error;
    }
  }
}

export const stripeTool = new StripeTool();
