package com.agriconnect

import android.app.Application
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class AgriConnectApp : Application() {
    override fun onCreate() {
        super.onCreate()
        // Initialize Firebase, Cloudinary, etc., here later
    }
}
