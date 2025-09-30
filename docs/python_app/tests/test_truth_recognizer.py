import unittest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from truth_recognizer import TruthRecognizer
from models import StructuredTriple

class TestTruthRecognizer(unittest.TestCase):

    @patch('truth_recognizer.spacy.load')
    def setUp(self, mock_spacy_load):
        self.mock_nlp = MagicMock()
        mock_spacy_load.return_value = self.mock_nlp
        self.truth_recognizer = TruthRecognizer()

    @patch('truth_recognizer.requests.get')
    @patch('truth_recognizer.BeautifulSoup')
    def test_fetch_web_content_success(self, MockBeautifulSoup, mock_requests_get):
        """Test fetching web content successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><body><p>Test content.</p></body></html>"
        mock_requests_get.return_value = mock_response
        
        mock_soup_instance = MagicMock()
        mock_soup_instance.get_text.return_value = "Test content."
        MockBeautifulSoup.return_value = mock_soup_instance

        content = self.truth_recognizer.search_and_extract_text("Test Topic")
        self.assertEqual(content, "Test content.")
        mock_requests_get.assert_called_once_with("https://en.wikipedia.org/wiki/Test_Topic", headers={'User-Agent': 'AgileMind/0.1 (agile.mind.project; cool@example.com)'}, timeout=10)
        MockBeautifulSoup.assert_called_once_with(mock_response.content, "html.parser")

    @patch('truth_recognizer.requests.get')
    def test_fetch_web_content_failure(self, mock_requests_get):
        """Test fetching web content with a failed request."""
        mock_requests_get.side_effect = Exception("Connection error")

        content = self.truth_recognizer.search_and_extract_text("http://example.com")
        self.assertIsNone(content)

    def test_text_to_triples_simple(self):
        """Test converting simple text to structured triples."""
        mock_doc = MagicMock()
        mock_sent = MagicMock()
        mock_sent.text = "Socrates is a man."
        mock_sent.root.text = "is"
        mock_sent.root.head.text = "Socrates"
        mock_sent.root.children = []
        
        # Mock dependencies for subject, object, relationship extraction
        mock_socrates = MagicMock(text="Socrates", dep_="nsubj")
        mock_man = MagicMock(text="man", dep_="attr")
        mock_is = MagicMock(text="is", dep_="ROOT")
        
        mock_sent.ents = [] # No named entities for this simple case
        mock_sent.noun_chunks = [MagicMock(text="Socrates"), MagicMock(text="a man")]
        
        # Simulate the dependency parsing for 


        mock_sent.root.children = [mock_socrates, mock_man]
        mock_doc.sents = [mock_sent]
        self.mock_nlp.return_value = mock_doc

        triples = self.truth_recognizer.text_to_triples("Socrates is a man.")
        self.assertEqual(len(triples), 1)
        self.assertIsInstance(triples[0], StructuredTriple)
        self.assertEqual(triples[0].subject, "Socrates")
        self.assertEqual(triples[0].relationship, "IS_A")
        self.assertEqual(triples[0].object, "man")

    def test_text_to_triples_no_triples(self):
        """Test converting text with no clear triples."""
        mock_doc = MagicMock()
        mock_sent = MagicMock()
        mock_sent.text = "Hello world!"
        mock_sent.root.text = "Hello"
        mock_sent.root.children = []
        mock_sent.ents = []
        mock_sent.noun_chunks = []
        mock_doc.sents = [mock_sent]
        self.mock_nlp.return_value = mock_doc

        triples = self.truth_recognizer.text_to_triples("Hello world!")
        self.assertEqual(len(triples), 0)

    @patch('truth_recognizer.requests.get')
    @patch('truth_recognizer.BeautifulSoup')
    def test_search_and_extract_success(self, MockBeautifulSoup, mock_requests_get):
        """Test searching and extracting information successfully."""
        # Mock the search request
        mock_search_response = MagicMock()
        mock_search_response.status_code = 200
        mock_search_response.text = '<html><body><a href="http://example.com/socrates">Socrates</a></body></html>'
        
        # Mock the content request
        mock_content_response = MagicMock()
        mock_content_response.status_code = 200
        mock_content_response.text = "<html><body><p>Socrates was a philosopher.</p></body></html>"
        
        mock_requests_get.side_effect = [mock_search_response, mock_content_response]
        
        # Mock BeautifulSoup for search results
        mock_search_soup = MagicMock()
        mock_link = MagicMock()
        mock_link.get.return_value = "http://example.com/socrates"
        mock_search_soup.find_all.return_value = [mock_link]
        
        # Mock BeautifulSoup for content extraction
        mock_content_soup = MagicMock()
        mock_content_soup.get_text.return_value = "Socrates was a philosopher."
        
        MockBeautifulSoup.side_effect = [mock_search_soup, mock_content_soup]
        
        # Mock the text_to_triples method
        self.truth_recognizer._text_to_triples = MagicMock(return_value=[
            StructuredTriple(subject="Socrates", relationship="WAS", object="philosopher")
        ])

        triples = self.truth_recognizer.investigate("Socrates")
        self.assertEqual(len(triples), 1)
        self.assertEqual(triples[0].subject, "Socrates")
        self.assertEqual(triples[0].relationship, "WAS")
        self.assertEqual(triples[0].object, "philosopher")

    @patch('truth_recognizer.requests.get')
    def test_search_and_extract_failure(self, mock_requests_get):
        """Test searching and extracting with failed requests."""
        mock_requests_get.side_effect = Exception("Network error")

        triples = self.truth_recognizer.investigate("Socrates")
        self.assertEqual(len(triples), 0)

if __name__ == '__main__':
    unittest.main()

