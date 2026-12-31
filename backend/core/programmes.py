"""Shared programme content for the home and solutions pages."""

PROGRAMMES = [
    {'slug': 'digital-learning', 'title': 'AI-supported Learning & School Management',
     'audience': 'For learners and schools', 'image': 'digital-learning',
     'description': 'Personalised practice, curriculum-aligned resources, and classroom records that help learners progress and teachers identify where support is needed.',
     'features': ['Adaptive practice and learning resources', 'Attendance, assessment, and progress reporting', 'School and parent communication']},
    {'slug': 'youth-skilling', 'title': 'Youth Skilling & Innovation Hubs',
     'audience': 'For young people', 'image': 'youth-innovation',
     'description': 'Practical technology training that connects learning with useful projects, entrepreneurship, and preparation for digital work.',
     'features': ['Coding, web and app development', 'Design, animation, and content creation', 'Freelancing, business skills, and mentorship']},
    {'slug': 'tech-for-her', 'title': 'Tech for Her', 'subtitle': 'Technology for the Girl Child',
     'audience': 'For girls and young women', 'image': 'tech-for-her',
     'description': 'Creating space for girls and young women to build digital confidence, explore technology, and take part in the digital future.',
     'features': ['Digital literacy and practical technology skills', 'Encouragement to explore STEM', 'Enquire about participation and partnerships']},
    {'slug': 'sindra', 'title': 'SINDRA',
     'subtitle': 'School Institutional Needs and Digital Readiness Assessment',
     'audience': 'For school leaders and institutions', 'image': 'sindra-assessment',
     'description': "Understand your school's institutional needs and digital readiness before planning the next step in its technology journey.",
     'features': ['School institutional needs assessment', 'Digital readiness assessment', 'A starting point for transformation planning']},
    {'slug': 'connectivity', 'title': 'Affordable Internet & Digital Devices',
     'audience': 'For schools and communities', 'image': 'school-connectivity',
     'description': 'Helping schools plan practical access to technology through internet connectivity, learning devices, and offline learning resources.',
     'features': ['School networks and community connectivity', 'Tablets, laptops, and shared-device learning', 'Preloaded content and offline learning support']},
    {'slug': 'digital-content', 'title': 'Localised Digital Content & Early Learning',
     'audience': 'For learners, teachers, and content creators', 'image': 'early-learning',
     'description': 'Locally relevant learning materials that make lessons more engaging, with particular attention to early childhood literacy, numeracy, and creativity.',
     'features': ['Digital storybooks, quizzes, and workbooks', 'Learning games, animations, and STEM activities', 'Local-language and curriculum-aligned resources']},
    {'slug': 'teacher-support', 'title': 'Teacher Training & IT Support',
     'audience': 'For educators and school teams', 'image': 'teacher-training',
     'description': 'Supporting teachers to use technology in everyday lessons, with technical help that keeps school systems and equipment working.',
     'features': ['Digital literacy and classroom technology workshops', 'School websites, portals, and custom systems', 'Installation, maintenance, and ongoing IT support']},
]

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

PROGRAMME_CATEGORIES = {
    'digital-learning': 'learning', 'digital-content': 'learning',
    'youth-skilling': 'skills', 'tech-for-her': 'skills',
    'sindra': 'schools', 'connectivity': 'schools', 'teacher-support': 'schools',
}
for programme in PROGRAMMES:
    programme['category'] = PROGRAMME_CATEGORIES[programme['slug']]
