from flask import Flask, request, send_file
import json
import os
from osgeo import ogr, osr
import uuid
import zipfile

app = Flask(__name__)

@app.route("/convert", methods=["POST"])
def convert_geojson_to_shapefile():
    try:
        geojson = request.get_json()

        folder = f"/tmp/{uuid.uuid4().hex}"
        os.makedirs(folder, exist_ok=True)

        geojson_path = os.path.join(folder, "input.geojson")
        with open(geojson_path, "w") as f:
            json.dump(geojson, f)

        shp_path = os.path.join(folder, "output.shp")

        driver = ogr.GetDriverByName("ESRI Shapefile")

        data_source = driver.CreateDataSource(shp_path)

        srs = osr.SpatialReference()
        srs.ImportFromEPSG(4326)

        layer = data_source.CreateLayer("layer", srs, ogr.wkbUnknown)

        props = geojson["features"][0]["properties"]
        for key in props:
            layer.CreateField(ogr.FieldDefn(key, ogr.OFTString))

        for feature in geojson["features"]:
            geom = ogr.CreateGeometryFromJson(json.dumps(feature["geometry"]))
            feature_def = layer.GetLayerDefn()
            new_feature = ogr.Feature(feature_def)

            for key, value in feature["properties"].items():
                new_feature.SetField(key, str(value))

            new_feature.SetGeometry(geom)
            layer.CreateFeature(new_feature)

        data_source = None 

        zip_path = os.path.join(folder, "shapefile.zip")
        with zipfile.ZipFile(zip_path, "w") as zf:
            for ext in ["shp", "shx", "dbf", "prj"]:
                file_path = os.path.join(folder, f"output.{ext}")
                if os.path.exists(file_path):
                    zf.write(file_path, arcname=f"output.{ext}")

        return send_file(zip_path, as_attachment=True)

    except Exception as e:
        return {"error": str(e)}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
