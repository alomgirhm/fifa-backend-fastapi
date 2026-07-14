from passlib.context import CryptContext

# পাসওয়ার্ড হ্যাশ করার জন্য পাসলিব-এর bcrypt অ্যালগরিদম সেটআপ করা হচ্ছে
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash(password: str):
    """
    এই ফাংশনটি ইউজার বা অ্যাডমিনের পাসওয়ার্ডকে হ্যাশ (অচেনা কোড) করে দেবে
    """
    return pwd_context.hash(password)


def verify(plain_password, hashed_password):
    """
    লগইনের সময় ইউজারের দেওয়া পাসওয়ার্ড এবং ডাটাবেজের হ্যাশ পাসওয়ার্ড মিলছে কি না তা যাচাই করবে
    """
    return pwd_context.verify(plain_password, hashed_password)