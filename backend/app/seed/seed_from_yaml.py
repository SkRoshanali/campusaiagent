import asyncio
import yaml
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import async_session_maker
from app.models.course import Course
from app.models.roadmap import RoadmapTopic, Problem

async def seed_from_yaml(yaml_file_path: str):
    """
    Seed courses, topics, and problems from a YAML file.
    
    YAML format:
    course: dsa
    name: "Data Structures & Algorithms"
    description: "..."
    icon_url: "..."
    topics:
      - slug: arrays-strings
        name: "Arrays & Strings"
        order: 1
        problems:
          - title: "Two Sum"
            difficulty: easy
            url: "https://leetcode.com/..."
            tags: [array, hashmap]
            estimated_minutes: 15
    """
    
    async with async_session_maker() as db:
        try:
            with open(yaml_file_path, 'r') as f:
                data = yaml.safe_load(f)
            
            if not data:
                print("YAML file is empty or invalid")
                return
            
            course_slug = data.get('course')
            course_name = data.get('name')
            course_desc = data.get('description', '')
            course_icon = data.get('icon_url')
            
            print(f"Seeding course: {course_name} ({course_slug})")
            
            # Check if course already exists
            result = await db.execute(
                select(Course).filter(Course.slug == course_slug)
            )
            course = result.scalars().first()
            
            if not course:
                course = Course(
                    slug=course_slug,
                    name=course_name,
                    description=course_desc,
                    icon_url=course_icon,
                    is_active=True
                )
                db.add(course)
                await db.flush()  # Flush to get course.id
                print(f"  ✓ Created course: {course_name}")
            else:
                print(f"  ℹ Course already exists: {course_name}")
            
            # Process topics
            topics_data = data.get('topics', [])
            for topic_index, topic_data in enumerate(topics_data):
                topic_slug = topic_data.get('slug')
                topic_name = topic_data.get('name')
                topic_order = topic_data.get('order', topic_index + 1)
                
                # Check if topic exists
                result = await db.execute(
                    select(RoadmapTopic).filter(
                        RoadmapTopic.course_id == course.id,
                        RoadmapTopic.slug == topic_slug
                    )
                )
                topic = result.scalars().first()
                
                if not topic:
                    topic = RoadmapTopic(
                        course_id=course.id,
                        slug=topic_slug,
                        name=topic_name,
                        order_index=topic_order
                    )
                    db.add(topic)
                    await db.flush()
                    print(f"  ✓ Created topic: {topic_name}")
                else:
                    print(f"  ℹ Topic already exists: {topic_name}")
                
                # Process problems
                problems_data = topic_data.get('problems', [])
                for prob_index, prob_data in enumerate(problems_data):
                    prob_title = prob_data.get('title')
                    prob_difficulty = prob_data.get('difficulty', 'medium')
                    prob_url = prob_data.get('url')
                    prob_tags = prob_data.get('tags', [])
                    prob_estimated = prob_data.get('estimated_minutes', 15)
                    
                    # Check if problem already exists
                    result = await db.execute(
                        select(Problem).filter(
                            Problem.topic_id == topic.id,
                            Problem.title == prob_title
                        )
                    )
                    problem = result.scalars().first()
                    
                    if not problem:
                        problem = Problem(
                            topic_id=topic.id,
                            title=prob_title,
                            difficulty=prob_difficulty,
                            external_url=prob_url,
                            tags=prob_tags,
                            order_index=prob_index + 1,
                            estimated_minutes=prob_estimated
                        )
                        db.add(problem)
                        print(f"    ✓ Created problem: {prob_title}")
                    else:
                        print(f"    ℹ Problem already exists: {prob_title}")
            
            # Commit all changes
            await db.commit()
            print(f"\n✅ Successfully seeded {course_name}!")
            
        except FileNotFoundError:
            print(f"Error: File not found: {yaml_file_path}")
        except yaml.YAMLError as e:
            print(f"Error: Invalid YAML format: {e}")
        except Exception as e:
            await db.rollback()
            print(f"Error during seeding: {e}")
            raise

# Script to seed from command line
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python seed_from_yaml.py <yaml_file_path>")
        print("Example: python seed_from_yaml.py app/seed/dsa.yaml")
        sys.exit(1)
    
    yaml_file = sys.argv[1]
    asyncio.run(seed_from_yaml(yaml_file))
