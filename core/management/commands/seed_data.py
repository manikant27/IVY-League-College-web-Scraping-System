from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import University, Opportunity, ScrapeLog


IVY_LEAGUE_UNIVERSITIES = [
    {
        'name': 'Harvard University',
        'website_url': 'https://gsas.harvard.edu/financial-support',
    },
    {
        'name': 'Yale University',
        'website_url': 'https://gsas.yale.edu/funding-support/fellowships',
    },
    {
        'name': 'Princeton University',
        'website_url': 'https://gradschool.princeton.edu/financial-support/fellowships',
    },
    {
        'name': 'Columbia University',
        'website_url': 'https://www.gs.columbia.edu/content/scholarships-and-financial-aid',
    },
    {
        'name': 'University of Pennsylvania',
        'website_url': 'https://srfs.upenn.edu/financial-aid/types-aid/scholarships',
    },
    {
        'name': 'Brown University',
        'website_url': 'https://www.brown.edu/academics/college/fellowships/',
    },
    {
        'name': 'Dartmouth College',
        'website_url': 'https://graduate.dartmouth.edu/funding',
    },
    {
        'name': 'Cornell University',
        'website_url': 'https://www.internationalstudents.cornell.edu/live/finances/scholarships',
    },
]


SAMPLE_OPPORTUNITIES = [
    {
        'university': 'Harvard University',
        'title': 'Harvard Presidential Scholarship',
        'description': 'Full funding for outstanding incoming doctoral students at Harvard. Covers tuition, stipend, and health insurance for 5 years.',
        'link': 'https://gsas.harvard.edu/financial-support/presidential-scholarship',
        'date_posted': '2024-09-15',
        'category': 'scholarship',
    },
    {
        'university': 'Harvard University',
        'title': 'Summer Research Internship — Harvard Medical School',
        'description': 'A 10-week intensive research program for undergraduate students at HMS labs.',
        'link': 'https://hms.harvard.edu/education/summer-programs',
        'date_posted': '2024-10-01',
        'category': 'internship',
    },
    {
        'university': 'Yale University',
        'title': 'Yale World Fellows Program',
        'description': 'A fellowship for mid-career leaders from around the world to spend a semester at Yale.',
        'link': 'https://worldfellows.yale.edu/',
        'date_posted': '2024-08-20',
        'category': 'fellowship',
    },
    {
        'university': 'Yale University',
        'title': 'Yale Poorvu Center Course Development Grant',
        'description': 'Grants for Yale faculty and graduate students to develop innovative course materials.',
        'link': 'https://poorvucenter.yale.edu/grants',
        'date_posted': '2024-09-05',
        'category': 'research',
    },
    {
        'university': 'Princeton University',
        'title': 'Princeton Gordon Wu Fellowship',
        'description': 'Supports doctoral students in engineering and applied science. Full tuition + stipend.',
        'link': 'https://gradschool.princeton.edu/financial-support/fellowships/gordon-wu',
        'date_posted': '2024-07-30',
        'category': 'fellowship',
    },
    {
        'university': 'Princeton University',
        'title': 'Princeton Undergraduate Research Program (PURP)',
        'description': 'Provides funding for undergraduates to conduct independent research with faculty mentors.',
        'link': 'https://research.princeton.edu/support/purp',
        'date_posted': '2024-10-12',
        'category': 'research',
    },
    {
        'university': 'Columbia University',
        'title': 'Columbia University Fu Foundation Engineering Fellowship',
        'description': 'Merit-based fellowship for graduate students in the School of Engineering and Applied Science.',
        'link': 'https://engineering.columbia.edu/fu-fellowship',
        'date_posted': '2024-08-01',
        'category': 'fellowship',
    },
    {
        'university': 'Columbia University',
        'title': 'Columbia Summer Internship — Data Science',
        'description': 'Opportunity for CS/Statistics students to intern in Columbia research labs over summer.',
        'link': 'https://datascience.columbia.edu/internship',
        'date_posted': '2024-11-01',
        'category': 'internship',
    },
    {
        'university': 'University of Pennsylvania',
        'title': 'Penn PhD Fellowships in Computational Biology',
        'description': 'Fully funded doctoral fellowships at the intersection of biology and computer science.',
        'link': 'https://www.med.upenn.edu/bgs/computational-biology-fellowship',
        'date_posted': '2024-09-20',
        'category': 'fellowship',
    },
    {
        'university': 'University of Pennsylvania',
        'title': 'Wharton Research Scholars Program',
        'description': 'Competitive scholarship for undergraduate students conducting faculty-supervised research at Wharton.',
        'link': 'https://wharton.upenn.edu/research-scholars',
        'date_posted': '2024-10-08',
        'category': 'scholarship',
    },
    {
        'university': 'Brown University',
        'title': 'Brown University Pathways to Science Program',
        'description': 'Research and internship opportunities for underrepresented students in STEM fields at Brown.',
        'link': 'https://www.brown.edu/academics/pathways-science',
        'date_posted': '2024-07-15',
        'category': 'research',
    },
    {
        'university': 'Brown University',
        'title': 'Brown UTRA — Undergraduate Teaching and Research Award',
        'description': 'Funds for undergraduates at Brown to pursue independent research or creative projects.',
        'link': 'https://www.brown.edu/research/utra',
        'date_posted': '2024-09-01',
        'category': 'research',
    },
    {
        'university': 'Dartmouth College',
        'title': 'Dartmouth Graduate Fellowship in Environmental Studies',
        'description': 'A 2-year fellowship supporting research on climate change and environmental policy.',
        'link': 'https://graduate.dartmouth.edu/environmental-fellowship',
        'date_posted': '2024-08-10',
        'category': 'fellowship',
    },
    {
        'university': 'Dartmouth College',
        'title': 'Dartmouth Presidential Scholars Award',
        'description': 'Merit scholarship for exceptional incoming undergraduates. Covers full tuition for 4 years.',
        'link': 'https://admissions.dartmouth.edu/presidential-scholars',
        'date_posted': '2024-11-15',
        'category': 'scholarship',
    },
    {
        'university': 'Cornell University',
        'title': 'Cornell Presidential Life Sciences Fellowship',
        'description': 'Multi-year fellowship for PhD students in biological and life sciences at Cornell.',
        'link': 'https://gradschool.cornell.edu/financial-support/presidential-life-sciences',
        'date_posted': '2024-06-20',
        'category': 'fellowship',
    },
    {
        'university': 'Cornell University',
        'title': 'Cornell Tech Summer Internship Program',
        'description': 'Industry-aligned internship program for Cornell Tech students in NYC-based tech companies.',
        'link': 'https://tech.cornell.edu/internships',
        'date_posted': '2024-10-25',
        'category': 'internship',
    },
    {
        'university': 'Harvard University',
        'title': 'Harvard-MIT Division of Health Sciences & Technology Fellowship',
        'description': 'Interdisciplinary fellowship for students bridging engineering, medicine, and science.',
        'link': 'https://hst.mit.edu/fellowship',
        'date_posted': '2024-09-30',
        'category': 'fellowship',
    },
    {
        'university': 'Yale University',
        'title': 'Yale Climate Change Summer Institute',
        'description': 'Short-term research internship for undergraduates studying climate science at Yale School of Environment.',
        'link': 'https://environment.yale.edu/summer-institute',
        'date_posted': '2024-12-01',
        'category': 'internship',
    },
    {
        'university': 'Princeton University',
        'title': 'Princeton Scholarship for International Students',
        'description': 'Need-based scholarship available to all admitted international undergraduate students.',
        'link': 'https://admission.princeton.edu/cost-aid/international-students',
        'date_posted': '2024-08-05',
        'category': 'scholarship',
    },
    {
        'university': 'Columbia University',
        'title': 'Columbia Center for Career Education Internship Grant',
        'description': 'Financial support for Columbia students accepting unpaid or low-paid internships in public interest sectors.',
        'link': 'https://www.careereducation.columbia.edu/funding/internship-grants',
        'date_posted': '2024-11-20',
        'category': 'internship',
    },
]


class Command(BaseCommand):
    help = 'Seed the database with Ivy League universities and sample opportunities'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...\n')

        uni_objects = {}
        for uni_data in IVY_LEAGUE_UNIVERSITIES:
            uni, created = University.objects.get_or_create(
                name=uni_data['name'],
                defaults={'website_url': uni_data['website_url']}
            )
            uni_objects[uni.name] = uni
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f"  [{status}] {uni.name}")

        self.stdout.write('\nAdding sample opportunities...')
        opp_count = 0
        for opp_data in SAMPLE_OPPORTUNITIES:
            uni = uni_objects.get(opp_data['university'])
            if not uni:
                continue

            _, created = Opportunity.objects.get_or_create(
                link=opp_data['link'],
                defaults={
                    'university':   uni,
                    'title':        opp_data['title'],
                    'description':  opp_data['description'],
                    'date_posted':  opp_data['date_posted'],
                    'category':     opp_data['category'],
                    'is_new':       True,
                    'scraped_at':   timezone.now(),
                }
            )
            if created:
                opp_count += 1

        for uni in uni_objects.values():
            ScrapeLog.objects.get_or_create(
                university=uni,
                status='success',
                defaults={'message': 'Seed data loaded successfully.'}
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Seeding complete! '
                f'{len(uni_objects)} universities, '
                f'{opp_count} new opportunities added.'
            )
        )
