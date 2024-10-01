import os
import json
import openai
from datetime import datetime
from sqlalchemy import Column, Integer, String, Date
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class GeneratedContent(Base):
    __tablename__ = 'generated_content'
    id = Column(Integer, primary_key=True)
    content_type = Column(String)
    title = Column(String)
    date = Column(Date)
    filename = Column(String)
    last_updated = Column(Date)

# Setup OpenAI API
openai.api_key = 'your-api-key-here'

def gpt4_generate(prompt, json_schema=None):
    """
    Generate content using GPT-4 based on the given prompt.
    If a JSON schema is provided, the response will be formatted accordingly.
    """
    system_message = """You are an expert cricket analyst and writer, tasked with creating high-quality, SEO-optimized content about cricket. Your writing should:
    1. Use cricket-specific terminology and jargon appropriately.
    2. Include relevant statistics and data to support your analysis.
    3. Discuss players, teams, tournaments, and cricket concepts in depth.
    4. Use engaging, descriptive language that appeals to cricket enthusiasts.
    5. Incorporate keywords naturally throughout the content for SEO purposes.
    6. Structure content with clear headings, subheadings, and paragraphs for readability.
    7. Provide unique insights and analysis that go beyond basic match reports.
    8. Consider the global context of cricket, including various formats and international competitions.
    9. Address current trends, controversies, and developments in the cricket world.
    10. Ensure factual accuracy and cite sources when appropriate.

    Your goal is to create content that is informative, engaging, and optimized for search engines, establishing the website as a authoritative source for cricket information and analysis."""

    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
    ]
    
    if json_schema:
        messages.append({"role": "user", "content": f"Please provide the response in the following JSON schema: {json_schema}"})
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=messages,
            max_tokens=2000  # Adjust as needed
        )
        return response.choices[0].message['content']
    except Exception as e:
        print(f"Error in GPT-4 content generation: {str(e)}")
        return None

def generate_metadata(title, content):
    """
    Generate metadata for the content using GPT-4.
    """
    schema = {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "date": {"type": "string", "format": "date"},
            "tags": {"type": "array", "items": {"type": "string"}},
            "categories": {"type": "array", "items": {"type": "string"}},
            "description": {"type": "string"},
            "slug": {"type": "string"}
        }
    }
    
    prompt = f"Given the title '{title}' and the following content, generate appropriate metadata:\n\n{content[:500]}..."
    
    metadata_json = gpt4_generate(prompt, json_schema=json.dumps(schema))
    if metadata_json:
        try:
            metadata = json.loads(metadata_json)
            # Ensure the date is in the correct format
            metadata['date'] = datetime.strptime(metadata['date'], "%Y-%m-%d").date().isoformat()
            return metadata
        except json.JSONDecodeError:
            print("Error: Invalid JSON in metadata generation")
    
    # If GPT-4 fails or returns invalid JSON, generate basic metadata
    return {
        "title": title,
        "date": datetime.now().date().isoformat(),
        "tags": ["cricket"],
        "categories": ["Cricket"],
        "description": content[:200] + "...",
        "slug": title.lower().replace(" ", "-").replace(":", "").replace("'", "")
    }

def save_content(content_type, metadata, content):
    """
    Save the generated content to a file and update the database.
    """
    # Ensure the content directory exists
    os.makedirs(f"content/{content_type}", exist_ok=True)

    # Create the full content with frontmatter
    full_content = "---\n"
    for key, value in metadata.items():
        if isinstance(value, list):
            full_content += f"{key}: {json.dumps(value)}\n"
        else:
            full_content += f"{key}: \"{value}\"\n"
    full_content += "---\n\n" + content

    # Save the content to a file
    filename = f"content/{content_type}/{metadata['slug']}.md"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(full_content)

    # Update the database
    from main_script import Session  # Import here to avoid circular imports
    session = Session()
    new_content = GeneratedContent(
        content_type=content_type,
        title=metadata['title'],
        date=datetime.strptime(metadata['date'], "%Y-%m-%d").date(),
        filename=filename,
        last_updated=datetime.now().date()
    )
    session.add(new_content)
    session.commit()
    session.close()

def get_latest_content(session, content_type):
    """
    Retrieve the latest generated content of a specific type from the database.
    """
    return session.query(GeneratedContent).filter_by(content_type=content_type).order_by(GeneratedContent.date.desc()).first()

def update_existing_content(session, content_type, slug, new_content):
    """
    Update existing content in the database and file system.
    """
    existing_content = session.query(GeneratedContent).filter_by(content_type=content_type, filename=f"content/{content_type}/{slug}.md").first()
    if existing_content:
        existing_content.last_updated = datetime.now().date()
        session.commit()

        with open(existing_content.filename, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False