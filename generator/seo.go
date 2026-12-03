package main

import (
	"encoding/json"
	"encoding/xml"
	"fmt"
	"html/template"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"unicode/utf8"
)

// Search and social metadata: page titles and descriptions sized for search
// results, structured data, the Atom feed and the "Read next" links.

const (
	siteURL      = "https://rvier.fr/"
	personID     = "https://rvier.fr/#person"
	blogID       = "https://rvier.fr/posts/#blog"
	authorName   = "Benoît Hervier"
	defaultImage = "https://rvier.fr/images/og-rvier.png" // 1200x630, static/images/og-rvier.png
	titleSuffix  = ", Benoît HERVIER"
	maxTitle     = 65  // search results cut titles around 60 to 65 characters
	maxDesc      = 160 // and descriptions around 155 to 160
)

// PageTitle is the <title>: the post title, followed by the author's name
// only when both fit in a search result.
// A seoTitle in the front matter replaces the title there, not on the page.
func (p Post) PageTitle() string {
	t := p.Title
	if p.SEOTitle != "" {
		t = p.SEOTitle
	}
	if utf8.RuneCountInString(t+titleSuffix) <= maxTitle {
		return t + titleSuffix
	}
	return t
}

// MetaDescription is the description that fits in a search result: the
// front matter description when it is short enough, otherwise the shorter
// sharing text, otherwise the description cut at a word.
func (p Post) MetaDescription() string {
	for _, d := range []string{p.Description, p.OgDescription, p.Summary} {
		if d != "" && utf8.RuneCountInString(d) <= maxDesc {
			return d
		}
	}
	return cutAtWord(p.Description, maxDesc)
}

func cutAtWord(s string, n int) string {
	r := []rune(s)
	if len(r) <= n {
		return s
	}
	cut := string(r[:n-1])
	if i := strings.LastIndex(cut, " "); i > n/2 {
		cut = cut[:i]
	}
	return strings.TrimRight(cut, " ,;:.") + "…"
}

// OgImage is the picture shown when the post is shared.
func (p Post) OgImage() string {
	if p.Image != "" {
		return p.Image
	}
	return defaultImage
}

// Locale is the Open Graph locale of the post.
func (p Post) Locale() string {
	if p.Lang == "fr" {
		return "fr_FR"
	}
	return "en_US"
}

// ReadNext is the heading of the related posts list, in the post's language.
func (p Post) ReadNext() string {
	if p.Lang == "fr" {
		return "À lire aussi"
	}
	return "Read next"
}

func jsonLD(v any) (template.JS, error) {
	b, err := json.MarshalIndent(v, "  ", "  ")
	return template.JS(b), err
}

type ldRef struct {
	ID string `json:"@id"`
}

// JSONLD describes the post as a BlogPosting by the site's Person, part of
// the blog, with its breadcrumb.
func (p Post) JSONLD() (template.JS, error) {
	type author struct {
		Type string `json:"@type"`
		ID   string `json:"@id"`
		Name string `json:"name"`
		URL  string `json:"url"`
	}
	type posting struct {
		Type          string `json:"@type"`
		ID            string `json:"@id"`
		Headline      string `json:"headline"`
		Description   string `json:"description"`
		DatePublished string `json:"datePublished"`
		DateModified  string `json:"dateModified"`
		InLanguage    string `json:"inLanguage"`
		Keywords      string `json:"keywords,omitempty"`
		Image         string `json:"image"`
		URL           string `json:"url"`
		MainEntity    string `json:"mainEntityOfPage"`
		Author        author `json:"author"`
		Publisher     ldRef  `json:"publisher"`
		IsPartOf      ldRef  `json:"isPartOf"`
		TranslationOf *ldRef `json:"translationOfWork,omitempty"`
	}
	type crumb struct {
		Type     string `json:"@type"`
		Position int    `json:"position"`
		Name     string `json:"name"`
		Item     string `json:"item"`
	}
	type crumbs struct {
		Type  string  `json:"@type"`
		Items []crumb `json:"itemListElement"`
	}
	bp := posting{
		Type:          "BlogPosting",
		ID:            p.URL() + "#article",
		Headline:      p.Title,
		Description:   p.Description,
		DatePublished: p.Date,
		DateModified:  p.LastMod(),
		InLanguage:    p.Lang,
		Keywords:      p.Keywords,
		Image:         p.OgImage(),
		URL:           p.URL(),
		MainEntity:    p.URL(),
		Author:        author{Type: "Person", ID: personID, Name: authorName, URL: siteURL},
		Publisher:     ldRef{personID},
		IsPartOf:      ldRef{blogID},
	}
	// The English post is the original of a translated pair.
	if t := p.Translation; t != nil && p.Lang != "en" {
		bp.TranslationOf = &ldRef{t.URL() + "#article"}
	}
	home, blog := "Home", "Blog"
	if p.Lang == "fr" {
		home = "Accueil"
	}
	return jsonLD(map[string]any{
		"@context": "https://schema.org",
		"@graph": []any{bp, crumbs{Type: "BreadcrumbList", Items: []crumb{
			{"ListItem", 1, home, siteURL},
			{"ListItem", 2, blog, "https://rvier.fr/posts/"},
			{"ListItem", 3, p.Title, p.URL()},
		}}},
	})
}

// blogJSONLD describes the blog index: the Blog and the posts it lists.
func blogJSONLD(posts []Post) (template.JS, error) {
	type item struct {
		Type          string `json:"@type"`
		Headline      string `json:"headline"`
		URL           string `json:"url"`
		DatePublished string `json:"datePublished"`
		InLanguage    string `json:"inLanguage"`
	}
	items := make([]item, 0, len(posts))
	for _, p := range posts {
		items = append(items, item{"BlogPosting", p.Title, p.URL(), p.Date, p.Lang})
	}
	return jsonLD(map[string]any{
		"@context":    "https://schema.org",
		"@type":       "Blog",
		"@id":         blogID,
		"url":         "https://rvier.fr/posts/",
		"name":        "Blog, Benoît HERVIER",
		"description": "Articles about Go, Python, software engineering and plain-text productivity.",
		"inLanguage":  []string{"en", "fr"},
		"author":      ldRef{personID},
		"publisher":   ldRef{personID},
		"blogPost":    items,
	})
}

// linkRelated gives each post up to three others in its language, the ones
// sharing the most keywords first, then the most recent. Its own translation
// is left out: the post already links to it.
func linkRelated(posts []Post) {
	kw := func(p *Post) map[string]bool {
		m := map[string]bool{}
		for _, k := range strings.Split(strings.ToLower(p.Keywords), ",") {
			if k = strings.TrimSpace(k); k != "" {
				m[k] = true
			}
		}
		return m
	}
	keys := make([]map[string]bool, len(posts))
	for i := range posts {
		keys[i] = kw(&posts[i])
	}
	for i := range posts {
		p := &posts[i]
		type cand struct {
			post  *Post
			score int
		}
		var cs []cand
		for j := range posts {
			o := &posts[j]
			if i == j || o.Lang != p.Lang || o == p.Translation {
				continue
			}
			s := 0
			for k := range keys[i] {
				if keys[j][k] {
					s++
				}
			}
			cs = append(cs, cand{o, s})
		}
		// posts is sorted newest first, so a stable sort keeps that order
		// among posts with the same score.
		sort.SliceStable(cs, func(a, b int) bool { return cs[a].score > cs[b].score })
		p.Related = nil
		for _, c := range cs {
			if len(p.Related) == 3 {
				break
			}
			p.Related = append(p.Related, c.post)
		}
	}
}

// writeFeed writes public/posts/feed.xml, an Atom feed of every post.
func writeFeed(posts []Post) error {
	esc := func(s string) string {
		var b strings.Builder
		xml.EscapeText(&b, []byte(s))
		return b.String()
	}
	stamp := func(d string) string { return d + "T00:00:00Z" }
	updated := ""
	for _, p := range posts {
		if p.LastMod() > updated {
			updated = p.LastMod()
		}
	}
	var b strings.Builder
	b.WriteString("<?xml version=\"1.0\" encoding=\"utf-8\"?>\n")
	b.WriteString("<feed xmlns=\"http://www.w3.org/2005/Atom\">\n")
	b.WriteString("  <title>Blog, Benoît HERVIER</title>\n")
	b.WriteString("  <subtitle>Articles about Go, Python, software engineering and plain-text productivity.</subtitle>\n")
	b.WriteString("  <link rel=\"self\" type=\"application/atom+xml\" href=\"https://rvier.fr/posts/feed.xml\"/>\n")
	b.WriteString("  <link rel=\"alternate\" type=\"text/html\" href=\"https://rvier.fr/posts/\"/>\n")
	b.WriteString("  <id>https://rvier.fr/posts/</id>\n")
	fmt.Fprintf(&b, "  <updated>%s</updated>\n", stamp(updated))
	b.WriteString("  <author><name>Benoît Hervier</name><uri>https://rvier.fr/</uri></author>\n")
	b.WriteString("  <icon>https://rvier.fr/apple-touch-icon.png</icon>\n")
	for _, p := range posts {
		fmt.Fprintf(&b, "  <entry xml:lang=\"%s\">\n", p.Lang)
		fmt.Fprintf(&b, "    <title>%s</title>\n", esc(p.Title))
		fmt.Fprintf(&b, "    <link rel=\"alternate\" type=\"text/html\" href=\"%s\"/>\n", p.URL())
		fmt.Fprintf(&b, "    <id>%s</id>\n", p.URL())
		fmt.Fprintf(&b, "    <published>%s</published>\n", stamp(p.Date))
		fmt.Fprintf(&b, "    <updated>%s</updated>\n", stamp(p.LastMod()))
		fmt.Fprintf(&b, "    <summary>%s</summary>\n", esc(p.Description))
		for _, k := range strings.Split(p.Keywords, ",") {
			if k = strings.TrimSpace(k); k != "" {
				fmt.Fprintf(&b, "    <category term=\"%s\"/>\n", esc(k))
			}
		}
		b.WriteString("  </entry>\n")
	}
	b.WriteString("</feed>\n")
	return os.WriteFile(filepath.Join(outDir, "posts", "feed.xml"), []byte(b.String()), 0o644)
}
