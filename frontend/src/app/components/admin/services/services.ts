import {ChangeDetectorRef, Component, NgZone, OnInit} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {TranslateModule} from '@ngx-translate/core';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-admin-services',
  standalone: true,
  imports: [CommonModule, FormsModule, TranslateModule],
  templateUrl: './services.html',
  styleUrl: './services.scss'
})
export class ServicesComponent implements OnInit {
  services: any[] = [];
  protocols = ['HTTP', 'HTTPS', 'FTP', 'SSH', 'PING', 'LDAP', 'MYSQL', 'POSTGRESQL'];
  defaultPorts: { [key: string]: number } = {
    'HTTP': 80,
    'HTTPS': 443,
    'FTP': 21,
    'SSH': 22,
    'PING': 0,
    'LDAP': 389,
    'MYSQL': 3306,
    'POSTGRESQL': 5432
  };

  visibilities = ['PUBLIC', 'PRIVATE', 'TEAM'];
  teams: any[] = [];

  newService: any = {
    name: '',
    hostname: '',
    ip: '',
    port: 80,
    protocol: 'PING',
    refresh: 60,
    timeout: 5,
    visibility: 'PUBLIC',
    team_id: null
  };

  showAddForm = false;
  editingService: any = null;

  constructor(private apiService: ApiService, private cdr: ChangeDetectorRef ) {}

  ngOnInit() {
    this.loadServices();
    this.loadTeams();
  }

  loadServices() {
    console.log('ServicesComponent: Requesting services load (protected: true)...');
    this.apiService.getServices(true).subscribe({
      next: (data) => {
        console.log('ServicesComponent: Data received:', data);
        this.services = [...data]; // Force new reference
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error('ServicesComponent: Failed to load services:', err);
      }
    });
  }

  loadTeams() {
    this.apiService.getTeams().subscribe({
      next: (data) => {
        this.teams = [...data];
        this.cdr.detectChanges();
      },
      error: (err) => console.error('Error loading teams:', err)
    });
  }

  addService() {
    // Clean the payload to avoid 422 errors
    const payload = { ...this.newService };
    if (!payload.ip || payload.ip.trim() === '') {
      delete payload.ip;
    }

    console.log('Sending payload to create service:', payload);

    this.apiService.createService(payload).subscribe({
      next: () => {
        this.loadServices();
        this.showAddForm = false;
        this.resetForm();
      },
      error: (err) => {
        // The interceptor will handle displaying the modal
        console.error('AddService component error:', err);
      }
    });
  }

  editService(service: any) {
    this.editingService = { ...service };
    this.newService = { ...service };
    this.showAddForm = true;
    this.cdr.detectChanges();
  }

  saveService() {
    if (this.editingService) {
      this.updateService();
    } else {
      this.addService();
    }
  }

  updateService() {
    const payload = { ...this.newService };
    if (!payload.ip || payload.ip.trim() === '') {
      delete payload.ip;
    }

    console.log('Sending payload to update service:', payload);

    this.apiService.updateService(this.editingService.id, payload).subscribe({
      next: () => {
        this.loadServices();
        this.showAddForm = false;
        this.editingService = null;
        this.resetForm();
      },
      error: (err) => {
        console.error('UpdateService component error:', err);
      }
    });
  }

  onProtocolChange() {
    if (this.defaultPorts[this.newService.protocol] !== undefined) {
      this.newService.port = this.defaultPorts[this.newService.protocol];
      this.cdr.detectChanges();
    }
  }

  deleteService(id: number) {
    if (confirm('Sei sicuro di voler eliminare questo servizio?')) {
      this.apiService.deleteService(id).subscribe(() => this.loadServices());
    }
  }

  cancelEdit() {
    this.showAddForm = false;
    this.editingService = null;
    this.resetForm();
  }

  resetForm() {
    this.newService = {
      name: '',
      hostname: '',
      ip: '',
      port: 80,
      protocol: 'PING',
      refresh: 60,
      timeout: 5,
      visibility: 'PUBLIC',
      team_id: null
    };
    this.editingService = null;
  }
}
