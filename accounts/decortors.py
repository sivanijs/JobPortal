from django.shortcuts import redirect

def recruiter_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != 'recruiter':
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def jobseeker_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != 'jobseeker':
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper
