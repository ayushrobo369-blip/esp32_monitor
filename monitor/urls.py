from django.urls import path
from . import views

urlpatterns = [
    path('',                      views.dashboard,                  name='dashboard'),
    path('api/readings/',         views.ReadingIngestView.as_view(),name='ingest'),
    path('api/readings/list/',    views.ReadingListView.as_view(),  name='readings-list'),
    path('api/readings/stats/',   views.ReadingStatsView.as_view(), name='readings-stats'),
    path('api/snapshot/',         views.snapshot_ingest,            name='snapshot-ingest'),
    path('api/snapshots/',        views.SnapshotListView.as_view(), name='snapshots-list'),
    path('download/csv/',         views.download_csv,               name='download-csv'),
    path('download/json/',        views.download_json,              name='download-json'),
]