import json

with open("sample_data/sample_history.json", "r") as f:
    data = json.load(f)

num_none_tracks = 0
num_none_albums = 0
num_spotify_none = 0

unique_tracks = set()

for event in data:
    if(event["master_metadata_track_name"] is None):
        num_none_tracks += 1
    if(event["master_metadata_album_album_name"] is None):
        num_none_albums += 1
    if(event["spotify_track_uri"] is None):
        num_spotify_none += 1
    unique_tracks.add(event["spotify_track_uri"])

print(f"Number of None tracks: {num_none_tracks}")
print(f"Number of None albums: {num_none_albums}")
print(f"Number of None spotify_track_uri: {num_spotify_none}")
print(f"Number of unique tracks: {len(unique_tracks)}")
print(f"Number of listening events: {len(data)}")