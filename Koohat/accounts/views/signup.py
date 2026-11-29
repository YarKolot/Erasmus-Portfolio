from accounts.forms import SignUpForm
from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render
from .is_valid_password import is_valid_password 

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            password = form.cleaned_data.get("password1")

            if not is_valid_password(password):
                messages.error(
                    request,
                    "Password must be at least 8 characters long and include a lowercase letter, an uppercase letter, a number, and a special character."
                )
                return render(request, "accounts/signup.html", {"form": form})

            user = form.save()
            login(request, user)
            return redirect("index")

        else:
            for field, errors in form.errors.items():
                for error in errors:

                    if field == "password2" and "didn't match" in error:
                        messages.error(request, "The passwords do not match.")
                        continue
                    if field == "__all__":
                        messages.error(request, error)
                        continue

                    friendly_names = {
                        "username": "Username",
                        "password1": "Password",
                        "password2": "Password confirmation",
                    }

                    field_label = friendly_names.get(field, field.capitalize())
                    messages.error(request, f"{field_label}: {error}")

    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})
