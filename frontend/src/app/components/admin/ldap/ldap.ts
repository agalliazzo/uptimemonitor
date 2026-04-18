import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {TranslateModule} from '@ngx-translate/core';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-ldap',
  standalone: true,
  imports: [CommonModule, FormsModule, TranslateModule],
  templateUrl: './ldap.html'
})
export class LdapComponent implements OnInit {
  config: any = {};
  mappings: any[] = [];
  teams: any[] = [];

  newMapping = {
    ldap_group: '',
    team_id: 0
  };

  loading = false;
  message = '';
  isError = false;

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.loading = true;
    this.apiService.getLdapConfig().subscribe({
      next: (data) => {
        this.config = data;
        this.loading = false;
      },
      error: (err) => {
        console.error('Error loading LDAP config', err);
        this.loading = false;
      }
    });

    this.apiService.getLdapMappings().subscribe({
      next: (data) => {
        this.mappings = data;
      },
      error: (err) => console.error('Error loading LDAP mappings', err)
    });

    this.apiService.getTeams().subscribe({
      next: (data) => {
        this.teams = data;
        if (this.teams.length > 0) {
          this.newMapping.team_id = this.teams[0].id;
        }
      },
      error: (err) => console.error('Error loading teams', err)
    });
  }

  saveConfig(): void {
    this.apiService.updateLdapConfig(this.config).subscribe({
      next: () => {
        this.showMessage('Configuration saved successfully');
      },
      error: (err) => {
        this.showMessage('Error saving configuration', true);
        console.error(err);
      }
    });
  }

  addMapping(): void {
    if (!this.newMapping.ldap_group) return;

    this.apiService.createLdapMapping(this.newMapping).subscribe({
      next: (mapping) => {
        this.mappings.push(mapping);
        this.newMapping.ldap_group = '';
        this.showMessage('Mapping added');
      },
      error: (err) => {
        this.showMessage('Error adding mapping', true);
        console.error(err);
      }
    });
  }

  deleteMapping(id: number): void {
    this.apiService.deleteLdapMapping(id).subscribe({
      next: () => {
        this.mappings = this.mappings.filter(m => m.id !== id);
        this.showMessage('Mapping deleted');
      },
      error: (err) => {
        this.showMessage('Error deleting mapping', true);
        console.error(err);
      }
    });
  }

  showMessage(msg: string, isError = false): void {
    this.message = msg;
    this.isError = isError;
    setTimeout(() => {
      this.message = '';
    }, 3000);
  }
}
