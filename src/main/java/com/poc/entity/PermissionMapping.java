package com.poc.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Index;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;

@Entity
@Table(name = "permission_mappings",
    uniqueConstraints = @UniqueConstraint(name = "unique_permission", columnNames = {"user_id", "lab_id", "master_data_type_id"}),
    indexes = {
        @Index(name = "idx_permission_mappings_user_id", columnList = "user_id"),
        @Index(name = "idx_permission_mappings_lab_id", columnList = "lab_id"),
        @Index(name = "idx_permission_mappings_master_data_type_id", columnList = "master_data_type_id"),
        @Index(name = "idx_permission_mappings_permission_level", columnList = "permission_level")
    })
public class PermissionMapping extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    public User user;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "lab_id", nullable = false)
    public LabId labId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "master_data_type_id", nullable = false)
    public MasterDataType masterDataType;

    @Column(name = "permission_level", length = 2)
    public String permissionLevel;
}
