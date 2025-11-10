/**
 * Tavily Search Tool - Tavily Search API wrapper
 * Handles web search and information retrieval
 */

import axios, { AxiosInstance } from 'axios';

export interface SearchRequest {
  query: string;
  searchDepth?: 'basic' | 'advanced';
  includeAnswer?: boolean;
  includeImages?: boolean;
  includeRawContent?: boolean;
  maxResults?: number;
  includeDomains?: string[];
  excludeDomains?: string[];
}

export interface SearchResult {
  title: string;
  url: string;
  content: string;
  score: number;
  rawContent?: string;
}

export interface SearchResponse {
  answer?: string;
  query: string;
  results: SearchResult[];
  images?: string[];
  responseTime: number;
}

class TavilySearchTool {
  private client: AxiosInstance;
  private apiKey: string;

  constructor() {
    this.apiKey = process.env.TAVILY_API_KEY || '';

    if (!this.apiKey) {
      throw new Error('TAVILY_API_KEY environment variable is required');
    }

    this.client = axios.create({
      baseURL: 'https://api.tavily.com',
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Perform a web search
   */
  async search(request: SearchRequest): Promise<SearchResponse> {
    try {
      const payload = {
        api_key: this.apiKey,
        query: request.query,
        search_depth: request.searchDepth || 'basic',
        include_answer: request.includeAnswer ?? false,
        include_images: request.includeImages ?? false,
        include_raw_content: request.includeRawContent ?? false,
        max_results: request.maxResults || 5,
        include_domains: request.includeDomains,
        exclude_domains: request.excludeDomains,
      };

      const response = await this.client.post('/search', payload);

      return {
        answer: response.data.answer,
        query: response.data.query,
        results: response.data.results,
        images: response.data.images,
        responseTime: response.data.response_time,
      };
    } catch (error) {
      console.error('Error performing search:', error);
      throw error;
    }
  }

  /**
   * Perform a quick search with default settings
   */
  async quickSearch(query: string, maxResults: number = 5): Promise<SearchResult[]> {
    const response = await this.search({
      query,
      maxResults,
    });

    return response.results;
  }

  /**
   * Perform a search with an AI-generated answer
   */
  async searchWithAnswer(query: string): Promise<{ answer: string; results: SearchResult[] }> {
    const response = await this.search({
      query,
      includeAnswer: true,
      searchDepth: 'advanced',
    });

    return {
      answer: response.answer || '',
      results: response.results,
    };
  }

  /**
   * Search for images related to a query
   */
  async searchImages(query: string): Promise<string[]> {
    const response = await this.search({
      query,
      includeImages: true,
      maxResults: 10,
    });

    return response.images || [];
  }

  /**
   * Deep search with raw content
   */
  async deepSearch(query: string): Promise<SearchResponse> {
    return this.search({
      query,
      searchDepth: 'advanced',
      includeAnswer: true,
      includeRawContent: true,
      maxResults: 10,
    });
  }

  /**
   * Search within specific domains
   */
  async searchDomains(
    query: string,
    domains: string[]
  ): Promise<SearchResult[]> {
    const response = await this.search({
      query,
      includeDomains: domains,
    });

    return response.results;
  }

  /**
   * Search excluding specific domains
   */
  async searchExcludingDomains(
    query: string,
    excludeDomains: string[]
  ): Promise<SearchResult[]> {
    const response = await this.search({
      query,
      excludeDomains,
    });

    return response.results;
  }
}

export const tavilySearchTool = new TavilySearchTool();
