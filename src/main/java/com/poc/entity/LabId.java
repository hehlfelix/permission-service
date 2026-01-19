package com.poc.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "lab_ids")
public class LabId extends PanacheEntityBase {

    @Id
    @Column(name = "lab_id", length = 4, nullable = false)
    public String labId;
}