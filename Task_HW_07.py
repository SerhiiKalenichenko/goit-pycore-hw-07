from collections import UserDict
from datetime import datetime, timedelta, date
import calendar
import sys

class Field:
    def __init__(self, value):
        self.value = value

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value: str):
        v = ''.join(filter(str.isdigit, str(value)))
        if len(v) != 10:
            raise ValueError("Phone must contain 10 digits")
        super().__init__(v)

class Birthday(Field):
    def __init__(self, value: str):
        try:
            dt = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        super().__init__(dt)

class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone: str):
        self.phones.append(Phone(phone))

    def find_phone(self, phone: str):
        norm = ''.join(filter(str.isdigit, str(phone)))
        for p in self.phones:
            if p.value == norm:
                return p
        return None

    def edit_phone(self, old: str, new: str):
        p = self.find_phone(old)
        if not p:
            raise KeyError("Phone not found")
        p.value = Phone(new).value

    def add_birthday(self, bday: str):
        self.birthday = Birthday(bday)

    def __str__(self):
        phones = ", ".join(p.value for p in self.phones) if self.phones else "no phones"
        bday = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "no birthday"
        return f"{self.name.value}: {phones}; {bday}"

class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str):
        return self.data.get(name)

    def get_upcoming_birthdays(self, start: date | None = None, days: int = 7):
        today = start or date.today()
        end = today + timedelta(days=days)
        bucket = {}
        for rec in self.data.values():
            if not rec.birthday:
                continue
            b = rec.birthday.value
            nb = b.replace(year=today.year)
            if nb < today:
                nb = nb.replace(year=today.year + 1)
            if today <= nb < end:
                wd = nb.weekday()
                if wd == 5:
                    nb = nb + timedelta(days=2)
                elif wd == 6:
                    nb = nb + timedelta(days=1)
                label = f"{calendar.day_name[nb.weekday()]} ({nb.strftime('%d.%m.%Y')})"
                bucket.setdefault(label, []).append(rec.name.value)
        result = []
        for k in sorted(bucket, key=lambda s: datetime.strptime(s.split('(')[1][:-1], "%d.%m.%Y")):
            result.append(f"{k}: {', '.join(sorted(bucket[k]))}")
        return result

def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IndexError:
            return "Not enough arguments."
        except KeyError as e:
            return str(e)
        except ValueError as e:
            return str(e)
    return wrapper

def parse_input(user_input: str):
    parts = user_input.strip().split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]

@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    msg = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Contact added."
    if phone:
        record.add_phone(phone)
    return msg

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError("Contact not found.")
    record.edit_phone(old_phone, new_phone)
    return "Phone updated."

@input_error
def show_phones(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None:
        return "Contact not found."
    if not record.phones:
        return "No phones."
    return ", ".join(p.value for p in record.phones)

@input_error
def show_all(args, book: AddressBook):
    if not book.data:
        return "No contacts."
    return "\n".join(str(r) for r in book.values())

@input_error
def add_birthday(args, book: AddressBook):
    name, bday, *_ = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
    record.add_birthday(bday)
    return "Birthday added."

@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None or not record.birthday:
        return "Birthday not set."
    return record.birthday.value.strftime("%d.%m.%Y")

@input_error
def birthdays(args, book: AddressBook):
    lines = book.get_upcoming_birthdays()
    return "\n".join(lines) if lines else "No birthdays next week."

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        try:
            user_input = input("Enter a command: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGood bye!")
            break
        command, args = parse_input(user_input)
        if command in ["close", "exit"]:
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phones(args, book))
        elif command == "all":
            print(show_all(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        elif command == "":
            continue
        else:
            print("Invalid command.")

if __name__ == "__main__":
    sys.exit(main())
