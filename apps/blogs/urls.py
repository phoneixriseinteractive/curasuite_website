"""CuraSuite — Blogs URLs"""
from django.urls import path
from . import views

app_name = "blogs"

urlpatterns = [
    path("",                        views.blog_list,     name="list"),
    path("category/<slug:slug>/",   views.blog_category, name="category"),
    path("tag/<slug:slug>/",        views.blog_tag,      name="tag"),
    path("<slug:slug>/like/",       views.blog_like,     name="like"),
    path("<slug:slug>/rate/",       views.blog_rate,     name="rate"),
    path("<slug:slug>/comment/",    views.blog_comment,  name="comment"),
    path("<slug:slug>/",            views.blog_detail,   name="detail"),
]
