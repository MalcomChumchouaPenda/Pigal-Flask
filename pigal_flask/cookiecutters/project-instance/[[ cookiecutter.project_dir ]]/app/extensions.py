from pigal_flask.extensions import ProjectUI, ProjectAPI, ProjectDB


db = ProjectDB()
ui = ProjectUI()
api = ProjectAPI()
