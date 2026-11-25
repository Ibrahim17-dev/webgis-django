from django.shortcuts import render


def home(request):
    return render(request, "webgis/home.html")


def petadua(request):
    return render(request, "webgis/petadua.html")
