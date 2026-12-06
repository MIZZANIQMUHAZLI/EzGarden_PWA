
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class EzGardenSitemap(Sitemap):

    protocol = "https"

    def items(self):
        return ["login"]

    def location(self, item):
        return reverse(item)
