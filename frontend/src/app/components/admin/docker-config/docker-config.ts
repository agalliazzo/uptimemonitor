import { ChangeDetectorRef, Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {TranslateModule} from '@ngx-translate/core';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-admin-docker-config',
  standalone: true,
  imports: [CommonModule, FormsModule, TranslateModule],
  templateUrl: './docker-config.html',
  styleUrl: './docker-config.scss'
})
export class DockerConfigComponent implements OnInit {
  configs: any = {
    docker_conn_type: 'unix://',
    docker_host: '/var/run/docker.sock',
    docker_port: ''
  };

  constructor(private apiService: ApiService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.loadConfigs();
  }

  loadConfigs() {
    this.apiService.getConfigurations().subscribe(data => {
      data.forEach((c: any) => {
        if (this.configs.hasOwnProperty(c.key)) {
          this.configs[c.key] = c.value;
        }
      });
      this.cdr.detectChanges();
    });
  }

  saveAllConfigs() {
    const keys = Object.keys(this.configs);
    let completed = 0;
    keys.forEach(key => {
      this.apiService.updateConfiguration(key, this.configs[key]).subscribe({
        next: () => {
          completed++;
          if (completed === keys.length) {
            alert('Configurazioni Docker salvate con successo!');
            this.loadConfigs();
          }
        },
        error: (err) => {
          console.error(`Error saving config ${key}:`, err);
        }
      });
    });
  }
}
