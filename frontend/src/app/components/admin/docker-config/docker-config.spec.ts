import { ComponentFixture, TestBed } from '@angular/core/testing';

import { DockerConfig } from './docker-config';

describe('DockerConfig', () => {
  let component: DockerConfig;
  let fixture: ComponentFixture<DockerConfig>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [DockerConfig]
    })
    .compileComponents();

    fixture = TestBed.createComponent(DockerConfig);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
