package com.poc.resource;

import com.poc.entity.LabId;
import com.poc.entity.MasterDataType;
import io.quarkus.logging.Log;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import java.util.List;

@Path("/reference-data")
@Produces(MediaType.APPLICATION_JSON)
public class ReferenceDataResource {

    @GET
    @Path("/master-data-types")
    public List<MasterDataType> getAllMasterDataTypes() {
        Log.info("getAllMasterDataTypes called");
        List<MasterDataType> result = MasterDataType.listAll();
        Log.infof("getAllMasterDataTypes returning %d master data types", result.size());
        return result;
    }

    @GET
    @Path("/labs")
    public List<String> getAllLabIds() {
        Log.info("getAllLabIds called");
        List<LabId> labs = LabId.listAll();
        List<String> result = labs.stream()
                .map(lab -> lab.labId)
                .toList();
        Log.infof("getAllLabIds returning %d lab IDs", result.size());
        return result;
    }
}
