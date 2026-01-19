package com.poc.resource;

import com.poc.dto.LabPermissionDto;
import com.poc.dto.MasterDataPermissionDto;
import com.poc.entity.MasterDataType;
import com.poc.entity.PermissionMapping;
import io.quarkus.logging.Log;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

@Path("/users/{userId}")
@Produces(MediaType.APPLICATION_JSON)
public class PermissionResource {

    @GET
    @Path("/master-data-types")
    public List<MasterDataType> getMasterDataTypes(@PathParam("userId") Long userId) {
        Log.infof("getMasterDataTypes called for userId=%d", userId);
        List<MasterDataType> result = PermissionMapping.find("select distinct pm.masterDataType from PermissionMapping pm where pm.user.id = ?1", userId)
                .list();
        Log.infof("getMasterDataTypes returning %d master data types for userId=%d", result.size(), userId);
        return result;
    }

    @GET
    @Path("/master-data-types/{masterDataTypeId}")
    public List<LabPermissionDto> getLabPermissionsForMasterDataType(
            @PathParam("userId") Long userId,
            @PathParam("masterDataTypeId") Long masterDataTypeId) {
        Log.infof("getLabPermissionsForMasterDataType called for userId=%d, masterDataTypeId=%d", userId, masterDataTypeId);
        List<PermissionMapping> mappings = PermissionMapping.find(
                "select pm from PermissionMapping pm join fetch pm.labId where pm.user.id = ?1 and pm.masterDataType.id = ?2",
                userId, masterDataTypeId).list();
        List<LabPermissionDto> result = mappings.stream()
                .map(pm -> new LabPermissionDto(pm.labId.labId, pm.permissionLevel))
                .toList();
        Log.infof("getLabPermissionsForMasterDataType returning %d lab permissions for userId=%d, masterDataTypeId=%d", result.size(), userId, masterDataTypeId);
        return result;
    }

    @GET
    @Path("/labs/{labId}")
    public List<MasterDataPermissionDto> getMasterDataPermissionsForLab(
            @PathParam("userId") Long userId,
            @PathParam("labId") String labId) {
        Log.infof("getMasterDataPermissionsForLab called for userId=%d, labId=%s", userId, labId);
        List<PermissionMapping> mappings = PermissionMapping.find(
                "select pm from PermissionMapping pm join fetch pm.masterDataType where pm.user.id = ?1 and pm.labId.labId = ?2",
                userId, labId).list();
        List<MasterDataPermissionDto> result = mappings.stream()
                .map(pm -> new MasterDataPermissionDto(
                        pm.masterDataType.id,
                        pm.masterDataType.name,
                        pm.permissionLevel))
                .toList();
        Log.infof("getMasterDataPermissionsForLab returning %d permissions for userId=%d, labId=%s", result.size(), userId, labId);
        return result;
    }
}
