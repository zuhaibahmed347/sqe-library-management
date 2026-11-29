"""
Library Management System

This module provides the core data structures and business logic for a
library management system. It includes:

- Book: Represents a single book in the catalog with ISBN, title, author,
  and copy count.
- Library: Manages the collection of books, registered members, and
  borrowing records. Supports searching, borrowing, fine calculation,
  and catalog export.
- Member: Represents a registered library member.
- Helper functions: ISBN/copy validation, fine tier classification,
  borrowing percentile calculation, and book popularity ranking.
"""


class LibraryIOError(Exception):
    """Raised when the library cannot read or write its catalog file."""
    pass


class Book:
    """Represents a single book in the library catalog.

    Attributes:
        isbn (str): 13-digit ISBN identifier for the book.
        title (str): Title of the book.
        author (str): Author name of the book.
        copies (int): Total number of copies owned by the library.
        available_copies (int): Number of copies currently available for borrowing.
        times_borrowed (int): Cumulative count of how many times this book has been borrowed.
    """

    def __init__(self, isbn, title, author, copies):
        """Initialize a Book instance after validating ISBN and copy count.

        Args:
            isbn (str): 13-digit ISBN string.
            title (str): Book title.
            author (str): Book author.
            copies (int): Total number of copies (must be non-negative).

        Raises:
            ValueError: If ISBN or copies fail validation.
        """
        # Validate inputs before assigning to instance attributes
        validate_isbn(isbn)
        validate_copies(copies)
        self.isbn = isbn
        self.title = title
        self.author = author
        self.copies = copies
        # Initially all copies are available; decremented when borrowed
        self.available_copies = copies
        # Tracks total number of times this book has been checked out
        self.times_borrowed = 0


class Library:
    """Manages the library's book catalog, member registry, and borrow records.

    Attributes:
        books (list[Book]): List of all books in the catalog.
        members (dict): Mapping of member_id (str) to Member objects.
        borrowed_counts (dict): Mapping of member_id (str) to the number
            of books currently borrowed by that member.
    """

    def __init__(self):
        """Initialize an empty library with no books, members, or borrow records."""
        self.books = []
        self.members = {}
        self.borrowed_counts = {}

    def add_book(self, book):
        """Add a book to the catalog.

        Args:
            book (Book): The book instance to add.

        Raises:
            ValueError: If a book with the same ISBN already exists in the catalog.
        """
        # Prevent duplicate ISBNs in the catalog
        if any(b.isbn == book.isbn for b in self.books):
            raise ValueError(f"Book with ISBN {book.isbn} already exists")
        self.books.append(book)

    def search_by_title(self, title):
        """Search for books by exact title match (case-insensitive).

        Args:
            title (str): The title to search for.

        Returns:
            list[Book]: All books whose title matches the given title
                (comparison is case-insensitive).
        """
        # Use casefold() for robust case-insensitive comparison
        results = [b for b in self.books if b.title.casefold() == title.casefold()]
        return results

    def get_most_popular_book(self, borrow_counts):
        """Determine the most popular book based on a borrow-count mapping.

        Args:
            borrow_counts (dict): Mapping of book identifier (e.g., ISBN)
                to the number of times it has been borrowed.

        Returns:
            str or None: The identifier of the most-borrowed book,
                or None if the mapping is empty.
        """
        if not borrow_counts:
            return None
        # max() with key=borrow_counts.get returns the key with the highest value
        return max(borrow_counts, key=borrow_counts.get)

    def calculate_fine(self, days_late):
        """Calculate the overdue fine for a returned book.

        The fine is $0.50 per day of lateness, rounded to 2 decimal places.

        Args:
            days_late (int or float): Number of days the book is overdue.

        Returns:
            float: The fine amount. Returns 0.0 if days_late is negative
                (i.e., the book was returned on time or early).
        """
        # No fine if the book was not actually late
        if days_late < 0:
            return 0.0
        # Fine rate: $0.50 per day, rounded to 2 decimal places
        return round(days_late * 0.5, 2)

    def borrow_book(self, member_id, isbn):
        """Record a book borrow for a member, enforcing the 5-book limit.

        Args:
            member_id (str): The unique identifier of the borrowing member.
            isbn (str): The ISBN of the book being borrowed.

        Returns:
            bool: True if the borrow was successfully recorded.

        Raises:
            ValueError: If the member has already reached the maximum
                of 5 borrowed books.
        """
        # Retrieve the current number of books this member has borrowed
        current = self.borrowed_counts.get(member_id, 0)
        # Enforce the maximum borrow limit of 5 books per member
        if current >= 5:
            raise ValueError(f"Member {member_id} has reached the 5-book borrow limit")
        # Increment the member's borrow count
        self.borrowed_counts[member_id] = current + 1
        return True

    def total_available_copies(self):
        """Calculate the total number of available copies across all books.

        Returns:
            int: Sum of available_copies for every book in the catalog.
        """
        return sum(b.available_copies for b in self.books)

    def export_catalog(self, path):
        """Export the entire book catalog to a CSV file.

        Each line contains: isbn,title,author,copies

        Args:
            path (str): Filesystem path where the catalog file will be written.

        Raises:
            LibraryIOError: If the file cannot be written due to an OS-level error.
        """
        # Build CSV content: one line per book with comma-separated fields
        content = "\n".join(
            f"{b.isbn},{b.title},{b.author},{b.copies}" for b in self.books
        )
        try:
            with open(path, "w") as f:
                f.write(content)
        except OSError as e:
            # Wrap the OS error in a domain-specific exception
            raise LibraryIOError(f"Could not export catalog to {path}: {e}") from e


def fine_tier(days_overdue):
    """Classify the severity of an overdue fine into a tier.

    Tier boundaries:
        - 0 days:        "None"   (no fine)
        - 1 to 7 days:   "Low"
        - 8 to 14 days:  "Medium"
        - 15 to 30 days: "High"
        - 31+ days:      "Severe"

    Args:
        days_overdue (int or float): Number of days the book is overdue.

    Returns:
        str: The fine tier label ("None", "Low", "Medium", "High", or "Severe").

    Raises:
        ValueError: If days_overdue is negative.
    """
    # Negative overdue days are invalid input
    if days_overdue < 0:
        raise ValueError("days_overdue cannot be negative")
    if days_overdue == 0:
        return "None"
    elif 1 <= days_overdue <= 7:
        return "Low"
    elif 8 <= days_overdue <= 14:
        return "Medium"
    elif 15 <= days_overdue <= 30:
        return "High"
    else:
        return "Severe"


def validate_isbn(isbn):
    """Validate that an ISBN string meets the required format.

    Requirements:
        - Must be a string type.
        - Must not be empty.
        - Must contain only digit characters (0-9).
        - Must be exactly 13 characters long (ISBN-13 format).

    Args:
        isbn (str): The ISBN string to validate.

    Returns:
        bool: True if the ISBN is valid.

    Raises:
        ValueError: If any validation rule is violated.
    """
    # Type check: ISBN must be a string
    if not isinstance(isbn, str):
        raise ValueError("ISBN must be a string")
    # Empty string is not a valid ISBN
    if len(isbn) == 0:
        raise ValueError("ISBN cannot be empty")
    # ISBN-13 must consist entirely of digits
    if not isbn.isdigit():
        raise ValueError("ISBN must contain only digits")
    # ISBN-13 standard length is exactly 13 digits
    if len(isbn) != 13:
        raise ValueError("ISBN must be exactly 13 digits")
    return True


def validate_copies(copies):
    """Validate that the number of book copies is a non-negative integer.

    Args:
        copies (int): The number of copies to validate.

    Returns:
        bool: True if the value is valid.

    Raises:
        ValueError: If copies is not an integer, is a boolean, or is negative.
    """
    # Reject booleans explicitly (bool is a subclass of int in Python)
    # and any non-integer or negative value
    if not isinstance(copies, int) or isinstance(copies, bool) or copies < 0:
        raise ValueError("copies must be a non-negative integer")
    return True


class Member:
    """Represents a registered library member.

    Attributes:
        member_id (str): Unique identifier for the member.
        name (str): Full name of the member.
    """

    def __init__(self, member_id, name):
        """Initialize a Member instance.

        Args:
            member_id (str): Unique identifier for the member.
            name (str): Full name of the member.
        """
        self.member_id = member_id
        self.name = name


def borrow_percentile(member, library):
    """Return a member's borrowing percentile from lowest 0 to highest 100.

    The percentile is calculated by comparing the member's borrow count
    against all other registered members. A value of 100 means the member
    has borrowed the most books; 0 means the fewest.

    Args:
        member (Member or str): A Member object or a member_id string.
        library (Library): The library instance containing member and
            borrow-count data.

    Returns:
        float: The percentile value (0.0 to 100.0), rounded to 2 decimal places.

    Raises:
        ValueError: If the library has no registered members, the member
            ID is not a string, or the member is not found in the library.
    """
    # A library with no members cannot compute a meaningful percentile
    if not library.members:
        raise ValueError("Library has no registered members")

    # Accept either a Member object or a raw member_id string
    member_id = member.member_id if isinstance(member, Member) else member
    if not isinstance(member_id, str):
        raise ValueError("member must be a member ID or Member")
    if member_id not in library.members:
        raise ValueError("Member not found")

    # Collect borrow counts for all registered members
    counts = [library.borrowed_counts.get(mid, 0) for mid in library.members]
    target = library.borrowed_counts.get(member_id, 0)
    total_members = len(counts)
    # With only one member, they are trivially at the 100th percentile
    if total_members == 1:
        return 100.0

    # Count how many members have strictly fewer borrows than the target member
    rank_index = sum(count < target for count in counts)
    # Normalize to a 0-100 scale and round to 2 decimal places
    return round(rank_index / (total_members - 1) * 100, 2)


def rank_books_by_popularity(library):
    """Return the library's books ranked by popularity (most borrowed first).

    Books are sorted in descending order of times_borrowed. In case of a tie,
    books are sorted alphabetically by title (case-insensitive).

    Args:
        library (Library): The library instance whose books will be ranked.

    Returns:
        list[Book]: A new list of books sorted by popularity.
    """
    # Sort by times_borrowed descending; break ties alphabetically by title
    return sorted(library.books, key=lambda b: (-b.times_borrowed, b.title.casefold()))
