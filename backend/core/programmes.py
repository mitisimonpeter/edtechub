"""Shared hero scenes and approved programme catalogue."""
from .solution_catalogue import SOLUTIONS as PROGRAMMES

GALLERY = [
    {'image': 'digital-learning', 'caption': 'Digital confidence starts with hands-on learning.', 'alt': 'Illustrative scene of a Ugandan facilitator helping young adults learn with laptops'},
    {'image': 'tech-for-her', 'caption': 'A place for girls in technology.', 'alt': 'Illustrative scene of girls exploring electronics with a female mentor'},
    {'image': 'youth-innovation', 'caption': 'Turning ideas into practical digital skills.', 'alt': 'Illustrative scene of young Ugandan collaborators designing a technology project'},
    {'image': 'teacher-training', 'caption': 'Confident teachers. More engaging lessons.', 'alt': 'Illustrative scene of Ugandan teachers taking part in a technology workshop'},
    {'image': 'early-learning', 'caption': 'Curiosity, creativity, and the joy of learning.', 'alt': 'Illustrative scene of Ugandan children and a teacher using a shared learning tablet'},
    {'image': 'school-connectivity', 'caption': 'Connecting classrooms to new possibilities.', 'alt': 'Illustrative scene of a technician and teacher setting up a school computer lab'},
    {'image': 'sindra-assessment', 'caption': 'The right next step starts with understanding your school.', 'alt': 'Illustrative scene of a school team discussing institutional needs and digital readiness'},
]

# The same original photographs support both the hero and the storytelling gallery.
HERO_CONTENT = {
    'digital-learning': ('EDTECH Hub Uganda / Inclusive digital education',
        'Empowering youth through inclusive digital education.',
        'We are a Ugandan social innovation enterprise helping learners, teachers, schools, and communities build digital skills and new opportunities.',
        '#programmes', 'Explore our programmes'),
    'tech-for-her': ('Tech for Her / Technology for the Girl Child',
        'A digital future with girls at its heart.',
        'Create space for girls and young women to build confidence, develop practical skills, and explore technology.',
        '#tech-for-her', 'Discover Tech for Her'),
    'youth-innovation': ('Youth skilling & innovation',
        'Learn practical skills. Build something useful.',
        'Coding, design, digital content, entrepreneurship, and mentorship connect young people to real projects and future possibilities.',
        '#youth-skilling', 'Explore youth skilling'),
    'teacher-training': ('Teacher development & school support',
        'Confident teachers. Stronger digital classrooms.',
        'Support educators with practical training, classroom tools, and technical help that fits everyday teaching.',
        '#teacher-support', 'Explore teacher support'),
    'early-learning': ('Teacher Ade / Localised digital learning',
        'Small discoveries. A lifetime of learning.',
        'Explore playful early learning, locally relevant resources, and digital platforms including Teacher Ade and ED ClassMonitor.',
        '#platforms', 'Meet our digital platforms'),
    'school-connectivity': ('Connectivity, devices & IT services',
        'Connect your school to new possibilities.',
        'Plan internet access, shared learning devices, offline content, school websites, and ongoing technology support.',
        '#connectivity', 'Explore school technology'),
    'sindra-assessment': ('SINDRA / School digital readiness',
        'Understand your school. Plan the next step.',
        'School Institutional Needs and Digital Readiness Assessment helps start a focused conversation about your institution and its technology journey.',
        '#sindra', 'Discover SINDRA'),
}

for scene in GALLERY:
    scene['label'], scene['heading'], scene['description'], scene['target'], scene['button'] = HERO_CONTENT[scene['image']]
