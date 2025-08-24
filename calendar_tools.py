import json
from googleapiclient.errors import HttpError
from google_apis import create_service

client_secret = 'client_secret.json'

def construct_google_calendar_client(client_secret):
    """
    Constructs a Google Calendar API client.
    """
    API_NAME = 'calendar'
    API_VERSION = 'v3'
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    service = create_service(client_secret, API_NAME, API_VERSION, SCOPES)
    return service
   

calendar_service = construct_google_calendar_client(client_secret)

def create_calendar(calendar_name): 
    """
    Creates a new calendar.
    """
    calendar_list = {'summary': calendar_name}
    created_calendar = calendar_service.calendars().insert(body=calendar_list).execute()
    return created_calendar



def list_calendar_list(max_capacity=200):
    """
    Lists calendar lists until max_capacity.
    """
    if isinstance(max_capacity, str):
        max_capacity = int(max_capacity)
    
    all_calendars = []
    all_calendars_cleaned = []
    next_page_token = None
    capacity_tracker = 0

    while True:
        calendar_list = calendar_service.calendarList().list(
            maxResults=min(200, max_capacity - capacity_tracker),
            pageToken=next_page_token
        ).execute()
        calendars = calendar_list.get('items', [])
        all_calendars.extend(calendars)
        capacity_tracker += len(calendars)

        if capacity_tracker >= max_capacity:
            break

        next_page_token = calendar_list.get('nextPageToken')
        if not next_page_token:
            break
    
    for calendar in all_calendars:
        all_calendars_cleaned.append(
            {
                'id': calendar['id'],
                'name': calendar['summary'],
                'description': calendar.get('description', '')
            }
        )
    return all_calendars_cleaned



def list_calendar_events(calendar_id, max_capacity=20):
    """
    Lists events from a specified calendar.
    """
    if isinstance(max_capacity, str):
        max_capacity = int(max_capacity)
    
    all_events = []
    next_page_token = None
    capacity_tracker = 0

    while True:
        events_list = calendar_service.events().list(
            calendarId=calendar_id,
            maxResults=min(250, max_capacity - capacity_tracker),
            pageToken=next_page_token
        ).execute()

        events = events_list.get('items', [])
        all_events.extend(events)
        capacity_tracker += len(events)

        if capacity_tracker >= max_capacity:
            break

        next_page_token = events_list.get('nextPageToken')
        if not next_page_token:
            break

    return all_events



def insert_calendar_event(calendar_id, **kwargs):
    """
    Inserts an event into the specified calendar.
    """
    request_body = json.loads(kwargs['kwargs'])
    event = calendar_service.events().insert(
        calendarId=calendar_id,
        body=request_body
    ).execute()
    return event


def delete_calendar(calendar_id=None, calendar_name=None):
    """
    Deletes a calendar by its ID or name.
    """
    if calendar_id is None and calendar_name is not None:
        calendars = list_calendar_list()
        calendar = next((c for c in calendars if c['name'] == calendar_name), None)
        if not calendar:
            return {"status": "error", "message": f"Calendar '{calendar_name}' not found."}
        calendar_id = calendar['id']
    elif calendar_id is None:
        return {"status": "error", "message": "You must provide either calendar_id or calendar_name."}

    calendar_service.calendars().delete(calendarId=calendar_id).execute()
    return {"status": "success", "message": f"Calendar '{calendar_id}' deleted successfully."}



def delete_event(calendar_id, event_name):
    if not calendar_id or not event_name:
        return {"status": "error", "message": "Both calendar_id and event_name are required."}

    events = list_calendar_events(calendar_id=calendar_id, max_capacity=250)
    event_to_delete = next((e for e in events if e.get('summary') == event_name), None)

    if not event_to_delete:
        return {"status": "error", "message": f"No event named '{event_name}' found in calendar '{calendar_id}'."}

    calendar_service.events().delete(
        calendarId=calendar_id,
        eventId=event_to_delete['id']
    ).execute()

    return {"status": "success", "message": f"Event '{event_name}' deleted from calendar '{calendar_id}'."}

