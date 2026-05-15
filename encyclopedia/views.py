from django.shortcuts import render, redirect
from django import forms
from django.urls import reverse

import markdown2
import random

from . import util


class NewPageForm(forms.Form):
    title = forms.CharField(label="Title")
    content = forms.CharField(widget=forms.Textarea)


class EditPageForm(forms.Form):
    content = forms.CharField(widget=forms.Textarea)


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def entry(request, title):
    content = util.get_entry(title)

    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        })

    html_content = markdown2.markdown(content)

    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })


def search(request):
    query = request.GET.get("q")

    if query is None:
        return redirect("index")

    entries = util.list_entries()

    for entry_name in entries:
        if entry_name.lower() == query.lower():
            return redirect(reverse("entry", args=[entry_name]))

    results = []

    for entry_name in entries:
        if query.lower() in entry_name.lower():
            results.append(entry_name)

    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })


def new_page(request):

    if request.method == "POST":
        form = NewPageForm(request.POST)

        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]

            existing = util.get_entry(title)

            if existing is not None:
                return render(request, "encyclopedia/error.html", {
                    "message": "Entry already exists."
                })

            util.save_entry(title, content)

            return redirect(reverse("entry", args=[title]))

    return render(request, "encyclopedia/new_page.html", {
        "form": NewPageForm()
    })


def edit_page(request, title):

    existing_content = util.get_entry(title)

    if existing_content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        })

    if request.method == "POST":
        form = EditPageForm(request.POST)

        if form.is_valid():
            content = form.cleaned_data["content"]

            util.save_entry(title, content)

            return redirect(reverse("entry", args=[title]))

    form = EditPageForm(initial={
        "content": existing_content
    })

    return render(request, "encyclopedia/edit_page.html", {
        "title": title,
        "form": form
    })


def random_page(request):
    entries = util.list_entries()
    random_entry = random.choice(entries)

    return redirect(reverse("entry", args=[random_entry]))