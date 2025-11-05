from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import authenticate, login, get_user_model
from django.urls import reverse


class LoginView(View):
    template_name = "moma/login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("top")
        return render(request, self.template_name, {"error": None})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect("top")

        login_input = request.POST.get("login", "").strip()
        password = request.POST.get("password", "")

        username = login_input
        User = get_user_model()

        # If input looks like an email or matches an email, resolve to username
        try:
            user_by_email = User.objects.filter(email__iexact=login_input).first()
            if user_by_email:
                username = getattr(user_by_email, User.USERNAME_FIELD, user_by_email.get_username())
        except Exception:
            pass

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get("next") or reverse("top")
            return redirect(next_url)

        return render(request, self.template_name, {"error": "ログインに失敗しました。入力内容を確認してください。"})

