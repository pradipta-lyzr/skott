from utils import settings


def get_current_version() -> int:
    project = settings.db[settings.projects_collection_name].find_one(sort=[("schema_version", -1)])
    if project and "schema_version" in project:
        return project["schema_version"]
    return 0 

def migrate_to_version_2():
    result = settings.db[settings.projects_collection_name].update_many(
        { "topics.internet_search": { "$exists": False } },
        {
            "$set": {
                "topics.$[].internet_search": True,
                "schema_version": 2
            }
        }
    )
    return {"matched": result.matched_count, "modified": result.modified_count}



def migrate_to_version_3():
    result = settings.db[settings.projects_collection_name].update_many(
        { "image_library": { "$exists": False } },
        {
            "$set": {
                "image_library": True,
                "external_image_providers": True,
                "ai_image_providers": True,
                "schema_version": 3
            }
        }
    )
    
    
    
    
    return {"matched": result.matched_count, "modified": result.modified_count}
    