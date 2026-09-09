import os

from supabase import Client, create_client


def create_supabase_client() -> Client:
    supabase_url = os.environ["SUPABASE_URL"]
    supabase_key = os.environ["SUPABASE_KEY"]
    return create_client(supabase_url, supabase_key)