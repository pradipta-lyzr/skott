class ProjectManager:
    def __init__(self, collection: any) -> None:
        self.collection = collection

    def save_project(self, project_id: str, data: dict):
        """Update an existing project or insert a new project if it does not exist."""
        data.pop("_id", None)
        self.collection.update_one(
            {"project_id": project_id}, {"$set": data}, upsert=True
        )

    def get_all_projects(self) -> list:
        projects = list(self.collection.find())
        for project in projects:
            if "_id" in project:
                project["_id"] = str(project["_id"])
        return projects

    def delete_project(self, project_id: str):
        """Delete a project by its ID."""
        self.collection.delete_one({"project_id": project_id})

    def get_project(self, project_id: str) -> dict:
        """Retrieve a project by its ID."""
        project = self.collection.find_one({"project_id": project_id})
        project["_id"] = str(project["_id"])
        return project

    def create_project(self, data: dict):
        """Insert a new project into the database."""
        self.collection.insert_one(data)

    def get_projects_by_org(self, org: str) -> list:
        """Retrieve all projects associated with a specific organization."""
        projects = list(self.collection.find({"org": org}))

        for project in projects:
            if "_id" in project:
                project["_id"] = str(project["_id"])

        return projects


    def add_data(self, data: dict):
        self.collection.update_many(
            {}, {"$set": data}
        )
        print(f"Added data to all projects: {data}")