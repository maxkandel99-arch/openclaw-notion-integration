#!/usr/bin/env python3
"""
OpenClaw Notion Integration Skill
AI Notion Integration Tool
"""

import requests
import json
import argparse
import os
from typing import Dict, List, Any


class NotionClient:
    """Notion API Client"""
    
    def __init__(self, token: str = None):
        self.token = token or os.environ.get("NOTION_TOKEN", "")
        self.base_url = "https://api.notion.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
    
    def create_page(self, title: str, content: str = "", parent_id: str = None) -> Dict:
        """Create a new Notion page"""
        if not self.token:
            return {"error": "Notion token not set. Please set NOTION_TOKEN environment variable."}
        
        url = f"{self.base_url}/pages"
        
        # Build blocks
        blocks = []
        if content:
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"type": "text", "text": {"content": content[:2000]}}]
                }
            })
        
        data = {
            "parent": {"page_id": parent_id} if parent_id else {"type": "workspace"},
            "properties": {
                "title": {
                    "title": [{"text": {"content": title}}]
                }
            },
            "children": blocks
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def list_pages(self, parent_id: str = None) -> List[Dict]:
        """List all pages"""
        if not self.token:
            return [{"error": "Notion token not set"}]
        
        url = f"{self.base_url}/search"
        data = {
            "filter": {"property": "object", "value": "page"}
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=data)
            results = response.json().get("results", [])
            return [{"id": p["id"], "title": p["properties"]["title"]["title"][0]["text"]["content"] if p["properties"]["title"]["title"] else "Untitled"} for p in results]
        except Exception as e:
            return [{"error": str(e)}]


def create_page(title: str, content: str = "", token: str = None):
    """Create a new page"""
    client = NotionClient(token)
    result = client.create_page(title, content)
    
    if "error" in result:
        print(f"Error: {result['error']}")
        return False
    
    print(f"Page created: {result.get('id')}")
    return True


def list_pages(token: str = None):
    """List all pages"""
    client = NotionClient(token)
    pages = client.list_pages()
    
    print("=" * 50)
    print("Notion Pages")
    print("=" * 50)
    
    if not pages:
        print("No pages found")
        return
    
    for page in pages[:20]:
        if "error" in page:
            print(f"Error: {page['error']}")
            break
        print(f"- {page.get('title', 'Untitled')}")
        print(f"  ID: {page.get('id', 'N/A')}")
        print()


def main():
    parser = argparse.ArgumentParser(description='OpenClaw Notion Integration')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Create page
    create_parser = subparsers.add_parser('create', help='Create a new page')
    create_parser.add_argument('--title', '-t', required=True, help='Page title')
    create_parser.add_argument('--content', '-c', default='', help='Page content')
    create_parser.add_argument('--token', default=None, help='Notion token')
    
    # List pages
    list_parser = subparsers.add_parser('list', help='List all pages')
    list_parser.add_argument('--token', default=None, help='Notion token')
    
    args = parser.parse_args()
    
    if args.command == 'create':
        create_page(args.title, args.content, args.token)
    elif args.command == 'list':
        list_pages(args.token)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
