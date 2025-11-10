/**
 * Airtable Tool - Airtable API wrapper
 * Handles prospect management and outreach logging
 */

import Airtable from 'airtable';

export interface Prospect {
  id?: string;
  name: string;
  email: string;
  company?: string;
  phone?: string;
  status?: string;
  [key: string]: any;
}

export interface OutreachLog {
  prospectId: string;
  type: 'email' | 'phone' | 'meeting' | 'other';
  date: string;
  notes?: string;
  outcome?: string;
  [key: string]: any;
}

class AirtableTool {
  private base: any;
  private apiKey: string;
  private baseId: string;

  constructor() {
    this.apiKey = process.env.AIRTABLE_API_KEY || '';
    this.baseId = process.env.AIRTABLE_BASE_ID || '';

    if (!this.apiKey) {
      throw new Error('AIRTABLE_API_KEY environment variable is required');
    }

    if (!this.baseId) {
      throw new Error('AIRTABLE_BASE_ID environment variable is required');
    }

    Airtable.configure({
      apiKey: this.apiKey,
    });

    this.base = Airtable.base(this.baseId);
  }

  /**
   * Upsert prospects (create or update)
   */
  async upsertProspects(
    prospects: Prospect[],
    tableName: string = 'Prospects'
  ): Promise<Prospect[]> {
    try {
      const results: Prospect[] = [];

      for (const prospect of prospects) {
        if (prospect.id) {
          // Update existing prospect
          const record = await this.base(tableName).update(prospect.id, {
            ...prospect,
            id: undefined,
          });
          results.push({ id: record.id, ...record.fields } as Prospect);
        } else {
          // Create new prospect
          const record = await this.base(tableName).create(prospect);
          results.push({ id: record.id, ...record.fields } as Prospect);
        }
      }

      return results;
    } catch (error) {
      console.error('Error upserting prospects:', error);
      throw error;
    }
  }

  /**
   * Log outreach activity
   */
  async logOutreach(
    outreach: OutreachLog,
    tableName: string = 'Outreach'
  ): Promise<OutreachLog> {
    try {
      const record = await this.base(tableName).create({
        ProspectId: outreach.prospectId,
        Type: outreach.type,
        Date: outreach.date,
        Notes: outreach.notes,
        Outcome: outreach.outcome,
        ...outreach,
      });

      return { id: record.id, ...record.fields } as OutreachLog;
    } catch (error) {
      console.error('Error logging outreach:', error);
      throw error;
    }
  }

  /**
   * Get prospects by filter
   */
  async getProspects(
    filter?: string,
    tableName: string = 'Prospects'
  ): Promise<Prospect[]> {
    try {
      const records = await this.base(tableName)
        .select({
          filterByFormula: filter,
        })
        .all();

      return records.map(
        (record) => ({ id: record.id, ...record.fields } as Prospect)
      );
    } catch (error) {
      console.error('Error getting prospects:', error);
      throw error;
    }
  }

  /**
   * Get outreach logs for a prospect
   */
  async getOutreachLogs(
    prospectId: string,
    tableName: string = 'Outreach'
  ): Promise<OutreachLog[]> {
    try {
      const records = await this.base(tableName)
        .select({
          filterByFormula: `{ProspectId} = '${prospectId}'`,
        })
        .all();

      return records.map(
        (record) => ({ id: record.id, ...record.fields } as OutreachLog)
      );
    } catch (error) {
      console.error('Error getting outreach logs:', error);
      throw error;
    }
  }
}

export const airtableTool = new AirtableTool();
