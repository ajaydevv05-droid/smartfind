
import uuid


# A new ID is generated whenever the Django server process starts.
SERVER_INSTANCE_ID = str(uuid.uuid4())


class AutoLogoutOnServerRestartMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Check whether this browser session belongs to the current server.
        previous_server_id = request.session.get('_server_instance')

        if previous_server_id != SERVER_INSTANCE_ID:
            # Clear the previous login session.
            request.session.flush()

        # Save the current server ID in the session.
        request.session['_server_instance'] = SERVER_INSTANCE_ID

        response = self.get_response(request)

        return response
