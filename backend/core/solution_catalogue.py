"""Approved solution descriptions; no availability or impact claims are inferred."""

CATEGORIES = [
    ('education', 'Education Technology'),
    ('empowerment', 'Empowerment and Skills Development'),
    ('innovation', 'Artificial Intelligence and Innovation'),
    ('infrastructure', 'IT Services and Digital Infrastructure'),
    ('business', 'Agriculture and Business Technology'),
]


def solution(slug, title, category, image, audience, short, description, benefits, *, headline='', platform='', related=(), subtitle=''):
    return dict(slug=slug, title=title, category=category, image=image, audience=audience,
                short=short, description=description, features=benefits, headline=headline or title,
                platform=platform, related=related, subtitle=subtitle)


SOLUTIONS = [
    solution('teacher-ade', 'Teacher Ade', 'education', 'early-learning', 'Learners, families, and schools',
        'AI-powered, curriculum-aligned learning supports children as they practise through interactive activities, personalised support, and local-language learning resources.',
        'Teacher Ade supports learners, families, and schools with AI-powered, personalised learning. Interactive, curriculum-aligned activities and local-language support make learning more accessible and support children practise at their own pace.',
        ['Personalised learning activities', 'Curriculum-aligned practice', 'Local-language support'], headline='Learning that responds to each child.', platform='https://ade.edtechub.org/', related=('digital-content', 'digital-learning')),
    solution('ed-classmonitor', 'ED ClassMonitor', 'education', 'teacher-training', 'School leaders, teachers, and administrators',
        'Manage assessments, student records, and academic reporting in one platform, supporting school teams to make informed institutional decisions.',
        'ED ClassMonitor supports school leaders, teachers, and administrators to organise assessments, student records, and reporting. A shared view of academic information supports informed decisions and reduces the effort of managing school records.',
        ['Assessment management', 'Student records and reporting', 'Institutional decision support'], headline='Clearer school records. Better decisions.', platform='https://classmonitor.edtechub.org/', related=('sindra', 'teacher-support')),
    solution('sindra', 'SINDRA', 'education', 'programme-sindra', 'School leaders and institutions',
        'A structured assessment identifies institutional needs, evaluates digital readiness, and supports schools to plan an appropriate approach to transformation.',
        'SINDRA supports school leaders to understand institutional needs and assess digital readiness before selecting technology. The assessment informs appropriate transformation strategies, giving schools a clearer basis for prioritising resources, training, and implementation.',
        ['Institutional needs assessment', 'Digital readiness evaluation', 'Transformation recommendations'], headline='Assess first. Invest with purpose.', subtitle='School Institutional Needs and Digital Readiness Assessment', related=('connectivity', 'teacher-support', 'solar-classrooms')),
    solution('tech-for-her', 'Tech for Her', 'empowerment', 'programme-tech-for-her', 'Girls and young women',
        'Girls build digital literacy, STEM skills, and confidence through technology learning, mentorship, and opportunities to explore practical innovation.',
        'Tech for Her supports girls and young women through digital literacy, STEM education, technology skills, and mentorship. Practical learning and innovation encourage participants to explore technology and develop confidence in their abilities.',
        ['Digital literacy and STEM', 'Technology mentorship', 'Practical innovation'], headline='Technology for the Girl Child.', subtitle='Technology for the Girl Child', related=('youth-skilling', 'edtech-clubs')),
    solution('edtech-clubs', 'Edtech Clubs for Schools', 'education', 'programme-edtech-clubs', 'Learners and school communities',
        'School-based clubs introduce learners to coding, robotics, artificial intelligence, and creative problem solving through practical exploration and innovation.',
        'Edtech Clubs give schools a practical setting for introducing coding, robotics, artificial intelligence, and creativity. Learners explore ideas, develop problem-solving skills, and work on technology activities alongside their school community.',
        ['Coding and robotics exploration', 'Introduction to AI', 'Creativity and practical projects'], headline='Space to explore, build, and learn.', related=('teacher-support', 'tech-for-her', 'youth-skilling')),
    solution('gronera', 'Gronera', 'business', 'agriculture-market', 'Farmers, cooperatives, agribusinesses, and buyers',
        'An agricultural technology platform connects farmers, cooperatives, agribusinesses, and buyers with digital market opportunities and new business relationships.',
        'Gronera connects farmers, cooperatives, agribusinesses, and buyers through digital market opportunities. It provides a place to explore agricultural products and make connections that support trade within Uganda and beyond.',
        ['Agricultural product discovery', 'Producer and buyer connections', 'Digital market opportunities'], headline='Connecting agriculture to markets.', platform='https://gronera.com/', related=('gronera-bridge', 'edsacco')),
    solution('gronera-bridge', 'Gronera Bridge', 'business', 'programme-gronera-bridge', 'Businesses and organisations',
        'A separate business communication solution for bulk communications, API integration, and bulk SMS enquiries, supporting organisations to coordinate customer engagement.',
        'Gronera Bridge is a business communication and customer engagement solution for bulk communications, APIs, and bulk SMS. Discuss onboarding, channel availability, coverage, and integration requirements with the team before planning a rollout.',
        ['Bulk communication workflows', 'API integration enquiries', 'Bulk SMS planning'], headline='Business communication, connected.', related=('gronera', 'software-development')),
    solution('edsacco', 'EDSACCO', 'business', 'programme-edsacco', 'Cooperatives and their administrators',
        'Support cooperative savings, credit administration, member records, and financial reporting with a digital platform for day-to-day institutional management.',
        'EDSACCO supports cooperatives with digital tools for savings, credit administration, member records, and financial reporting. It supports administrators to organise information and manage the day-to-day work of a savings and credit cooperative.',
        ['Savings and credit administration', 'Cooperative member records', 'Financial reporting'], headline='Organised records for cooperatives.', platform='https://sacco.edtechub.org/', related=('gronera', 'software-development')),
    solution('it-managed-services', 'IT Support and Managed Services', 'infrastructure', 'programme-it-services', 'Schools and organisations',
        'Keep essential technology working with professional technical support, computer maintenance, networking, cybersecurity services, and ICT infrastructure management.',
        'Our technical support services support schools and organisations to maintain computers, networks, and ICT infrastructure. Discuss maintenance, troubleshooting, cybersecurity, and ongoing support needs so the scope can be matched to your systems and priorities.',
        ['Computer maintenance and support', 'Network troubleshooting', 'ICT infrastructure management'], headline='Support for the technology you rely on.', related=('connectivity', 'software-development')),
    solution('ai-machine-learning', 'Artificial Intelligence and Machine Learning', 'innovation', 'youth-innovation', 'Institutions, businesses, and communities',
        'Develop intelligent applications, automation, and data analytics that address local needs and support organisations to make practical use of artificial intelligence.',
        'We develop intelligent applications, automation systems, and data analytics for locally relevant needs. Work starts with the problem, available data, and intended users so an AI or machine learning approach can be assessed appropriately.',
        ['Intelligent application development', 'Workflow automation', 'Data analysis and insights'], headline='AI grounded in practical needs.', related=('technology-innovation', 'software-development', 'teacher-ade')),
    solution('technology-innovation', 'Technology and Innovation', 'innovation', 'programme-innovation', 'Organisations and community innovators',
        'Research, software engineering, and technology development turn practical African challenges into opportunities for useful, locally relevant digital solutions.',
        'Our technology and innovation work brings together research, software engineering, and development around practical African challenges. We work with organisations and communities to understand needs, explore ideas, and develop appropriate technical approaches.',
        ['Problem-led research', 'Software engineering', 'Locally relevant development'], headline='Useful ideas, developed with purpose.', related=('ai-machine-learning', 'youth-skilling', 'software-development')),
    solution('solar-classrooms', 'Solar-Powered Smart Classrooms', 'infrastructure', 'solar-classroom', 'Schools facing electricity and access barriers',
        'A sustainable digital learning initiative addresses electricity, connectivity, and device-access barriers through a coordinated approach to classroom technology.',
        'Solar-Powered Smart Classrooms addresses barriers to digital learning through a coordinated approach to electricity, connectivity, and devices. Discuss your school’s circumstances with the team to assess requirements and plan a suitable initiative.',
        ['Electricity access planning', 'Connected learning infrastructure', 'Shared digital learning devices'], headline='Learning access beyond the power barrier.', related=('sindra', 'connectivity', 'teacher-support')),
    solution('teacher-support', 'Teacher Professional Development', 'empowerment', 'teacher-training', 'Teachers and school teams',
        'Practical training equips teachers with digital skills and effective technology-supported methods for planning lessons, supporting learners, and improving classroom practice.',
        'Teacher Professional Development equips educators with practical digital skills and technology-supported teaching methods. Training connects tools to classroom needs, supporting teachers to plan lessons, work with digital resources, and support learners with confidence.',
        ['Practical educator digital skills', 'Technology-supported teaching', 'Classroom resource planning'], headline='Practical skills for everyday teaching.', related=('ed-classmonitor', 'digital-content', 'sindra')),
    solution('software-development', 'Software and Application Development', 'infrastructure', 'programme-software', 'Schools, institutions, and businesses',
        'Build custom websites, mobile applications, institutional platforms, and business management systems around your organisation’s users, workflows, and operational needs.',
        'Our development services cover custom websites, mobile applications, institutional platforms, and business management systems. We work with schools and organisations to clarify users, requirements, and workflows before agreeing a practical development scope.',
        ['Custom websites and portals', 'Mobile and web applications', 'Institutional management systems'], headline='Software shaped around your work.', related=('it-managed-services', 'gronera-bridge')),
    solution('connectivity', 'Digital Infrastructure and Connectivity', 'infrastructure', 'programme-connectivity', 'Schools and underserved communities',
        'Plan affordable connectivity, computer laboratories, educational devices, and offline learning infrastructure suited to your school’s resources and access needs.',
        'We support schools and communities to plan connectivity, computer laboratories, educational devices, and offline digital learning infrastructure. Shared-device access and preloaded resources can be considered alongside internet and network requirements.',
        ['Connectivity and school networks', 'Computer labs and devices', 'Offline learning infrastructure'], headline='A practical foundation for digital learning.', related=('solar-classrooms', 'sindra', 'it-managed-services')),
    solution('digital-learning', 'AI-supported Learning and School Management', 'education', 'programme-digital-learning', 'Learners, teachers, and schools',
        'Connect adaptive practice, curriculum-aligned resources, and school information so learners receive support and teachers can understand progress more clearly.',
        'AI-supported learning brings together personalised practice, curriculum-aligned materials, and progress information. Schools can discuss learning tools and management requirements as part of a coordinated approach to supporting teachers and learners.',
        ['Adaptive learning resources', 'Learner progress information', 'Connected school workflows'], headline='Connect learning with the right support.', related=('teacher-ade', 'ed-classmonitor')),
    solution('youth-skilling', 'Youth Skilling and Innovation Hubs', 'empowerment', 'programme-youth-skilling', 'Young people',
        'Build coding, design, content creation, and business skills through practical projects, mentorship, and preparation for digital work and entrepreneurship.',
        'Youth Skilling and Innovation Hubs connect technology training with useful projects. Young people explore coding, design, content creation, and business skills while developing practical experience relevant to digital work and entrepreneurship.',
        ['Coding and digital design', 'Project-based skills development', 'Business skills and mentorship'], headline='Build skills by putting them to work.', related=('tech-for-her', 'edtech-clubs', 'technology-innovation')),
    solution('digital-content', 'Localised Digital Content and Early Learning', 'education', 'programme-early-learning', 'Young learners, teachers, and content creators',
        'Locally relevant storybooks, learning games, animations, and curriculum resources support early literacy, numeracy, creativity, and engaging classroom activities.',
        'Localised content supports early literacy, numeracy, and creativity through storybooks, learning games, animations, and curriculum resources. Teachers and families can discuss appropriate language, learning level, and access requirements with our team.',
        ['Early literacy and numeracy', 'Local-language learning materials', 'Engaging classroom resources'], headline='Relevant content for the earliest steps.', related=('teacher-ade', 'teacher-support')),
]

BY_SLUG = {item['slug']: item for item in SOLUTIONS}

# Only these public destinations passed HTTPS checks during this review.
for slug in ('teacher-ade', 'ed-classmonitor'):
    BY_SLUG[slug]['platform_verified'] = True
    BY_SLUG[slug]['screenshot'] = True
