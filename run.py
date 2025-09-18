import sys
import os
from Integration import app
from Integration.Core.api_error import handle_errors 

if __name__ == "__main__":

    env = sys.argv[1]
    if env is None:
        env = "dev"
    stage = os.environ.get('STAGE')
    if stage is not None:
        if env == "dev":        
            os.environ['STAGE'] = 'dev'
        elif env == "qa":
            os.environ['STAGE'] = 'qa'
        elif env == "prod":
            os.environ['STAGE'] = 'prod'

    if len(sys.argv) > 2:
        os.environ['TASK'] = sys.argv[2]



    @app.errorhandler(Exception)
    def global_error_handler(err):
        return handle_errors(err)
    print("Running on port : {}".format(app.config["PORT_NUMBER"]))

    app.run(use_reloader=False, port=app.config["PORT_NUMBER"])
    print(app.url_map)

