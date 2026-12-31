from .company import COMPANY

SITE_URL = COMPANY['website'].rstrip('/')
COMPANY_NAME = COMPANY['brand']

PAGES = {
    'home': ('Edtech Hub Uganda | Skills, Learning & Digital Opportunity', 'AI education, digital literacy, teacher training, and education technology for schools and communities in Uganda.'),
    'about': ('About | Edtech Hub Uganda', 'Meet Edtech Hub Uganda, a Luweero-based social innovation enterprise supporting schools and young people build practical digital skills.'),
    'solutions': ('Programmes & Solutions | Edtech Hub Uganda', 'Explore our programmes: Tech for Her, SINDRA, youth skilling, AI-supported learning, digital platforms, teacher training, and school connectivity.'),
    'blog': ('Blog | Edtech Hub Uganda', 'Company news, classroom ideas, and stories about digital education from Edtech Hub Uganda.'),
    'contact': ('Contact | Edtech Hub Uganda', 'Contact Edtech Hub Uganda in Namaliga West, Bombo Town Council, Luweero District about school technology, pilot programs, digital learning, and partnerships.'),
    'privacy_policy': ('Privacy Policy | Edtech Hub Uganda', 'Learn how Edtech Hub Uganda handles newsletter subscriptions, contact enquiries, and child safeguarding.'),
}

PUBLIC_PAGES = tuple(PAGES)
