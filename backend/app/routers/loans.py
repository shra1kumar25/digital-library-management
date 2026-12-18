from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_roles
from app.models.book import Book
from app.models.loan import Loan, LoanStatus
from app.models.user import User, UserRole
from app.schemas.loan import LoanCreate, LoanResponse

router = APIRouter(prefix="/loans", tags=["Reservations and Borrowing"])

LOAN_PERIOD_DAYS = 14


# Student reserves a book
@router.post(
    "/reserve",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
)
def reserve_book(
    loan_data: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    book = db.get(Book, loan_data.book_id)

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No copies are currently available",
        )

    existing_loan = (
        db.query(Loan)
        .filter(
            Loan.student_id == current_user.id,
            Loan.book_id == book.id,
            Loan.status.in_([LoanStatus.RESERVED, LoanStatus.BORROWED]),
        )
        .first()
    )

    if existing_loan:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active reservation or loan for this book",
        )

    book.available_copies -= 1

    loan = Loan(
        student_id=current_user.id,
        book_id=book.id,
        status=LoanStatus.RESERVED,
    )

    db.add(loan)
    db.commit()
    db.refresh(loan)

    return loan


# Student views their own reservations and borrowing history
@router.get("/my", response_model=list[LoanResponse])
def get_my_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.STUDENT)),
):
    return (
        db.query(Loan)
        .filter(Loan.student_id == current_user.id)
        .order_by(Loan.reserved_at.desc())
        .all()
    )


# Librarian or Admin issues a reserved book
@router.post("/{loan_id}/issue", response_model=LoanResponse)
def issue_book(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.LIBRARIAN, UserRole.ADMIN)),
):
    loan = db.get(Loan, loan_id)

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reservation not found",
        )

    if loan.status != LoanStatus.RESERVED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only reserved books can be issued",
        )

    now = datetime.now(UTC)

    loan.status = LoanStatus.BORROWED
    loan.issued_at = now
    loan.due_date = now + timedelta(days=LOAN_PERIOD_DAYS)

    db.commit()
    db.refresh(loan)

    return loan


# Student can return their own book.
# Librarian or Admin can return any borrowed book.
@router.post("/{loan_id}/return", response_model=LoanResponse)
def return_book(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = db.get(Loan, loan_id)

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    is_student_owner = (
        current_user.role == UserRole.STUDENT and loan.student_id == current_user.id
    )

    is_library_staff = current_user.role in {
        UserRole.LIBRARIAN,
        UserRole.ADMIN,
    }

    if not is_student_owner and not is_library_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot return this loan",
        )

    if loan.status != LoanStatus.BORROWED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only borrowed books can be returned",
        )

    book = db.get(Book, loan.book_id)

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated book not found",
        )

    loan.status = LoanStatus.RETURNED
    loan.returned_at = datetime.now(UTC)
    book.available_copies += 1

    db.commit()
    db.refresh(loan)

    return loan


# Student cancels their own reservation.
# Librarian or Admin can cancel any reservation.
@router.post("/{loan_id}/cancel", response_model=LoanResponse)
def cancel_reservation(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = db.get(Loan, loan_id)

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reservation not found",
        )

    is_student_owner = (
        current_user.role == UserRole.STUDENT and loan.student_id == current_user.id
    )

    is_library_staff = current_user.role in {
        UserRole.LIBRARIAN,
        UserRole.ADMIN,
    }

    if not is_student_owner and not is_library_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot cancel this reservation",
        )

    if loan.status != LoanStatus.RESERVED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only active reservations can be cancelled",
        )

    book = db.get(Book, loan.book_id)

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated book not found",
        )

    loan.status = LoanStatus.CANCELLED
    book.available_copies += 1

    db.commit()
    db.refresh(loan)

    return loan


# Librarian or Admin views overdue loans
@router.get("/overdue", response_model=list[LoanResponse])
def get_overdue_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.LIBRARIAN, UserRole.ADMIN)),
):
    now = datetime.now(UTC)

    return (
        db.query(Loan)
        .filter(
            Loan.status == LoanStatus.BORROWED,
            Loan.due_date < now,
        )
        .order_by(Loan.due_date.asc())
        .all()
    )
