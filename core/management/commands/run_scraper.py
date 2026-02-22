from django.core.management.base import BaseCommand
from core.scraper import scrape_all_universities, scrape_university


class Command(BaseCommand):
    help = 'Run the web scraper for Ivy League universities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--id',
            type=int,
            help='ID of a specific university to scrape (optional)',
        )

    def handle(self, *args, **options):
        uni_id = options.get('id')

        if uni_id:
            self.stdout.write(f'Scraping university ID: {uni_id}...')
            result = scrape_university(uni_id)
            self.stdout.write(
                self.style.SUCCESS(
                    f"[{result['status'].upper()}] {result['message']}"
                )
            )
        else:
            self.stdout.write('Scraping ALL universities...')
            results = scrape_all_universities()
            for r in results:
                uni_name = r.get('university', 'Unknown')
                status   = r.get('status', 'unknown')
                msg      = r.get('message', '')
                new_count = r.get('new_count', 0)

                if status == 'success':
                    self.stdout.write(
                        self.style.SUCCESS(f"✅ {uni_name}: {new_count} new opportunities")
                    )
                elif status == 'no_change':
                    self.stdout.write(
                        self.style.WARNING(f"⚪ {uni_name}: No changes detected")
                    )
                else:
                    self.stdout.write(
                        self.style.ERROR(f"❌ {uni_name}: FAILED — {msg}")
                    )

            self.stdout.write(self.style.SUCCESS('\nScraping complete!'))
