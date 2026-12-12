package com.agriconnect.di

import android.content.Context
import androidx.room.Room
import com.agriconnect.data.local.AgriConnectDatabase
import com.agriconnect.data.local.dao.CartDao
import com.agriconnect.data.local.dao.NotificationDao
import com.agriconnect.data.local.dao.ProductDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): AgriConnectDatabase =
        Room.databaseBuilder(
            context,
            AgriConnectDatabase::class.java,
            AgriConnectDatabase.DATABASE_NAME,
        )
            .fallbackToDestructiveMigration()   // dev only — use migrations in production
            .build()

    @Provides
    @Singleton
    fun provideProductDao(db: AgriConnectDatabase): ProductDao = db.productDao()

    @Provides
    @Singleton
    fun provideCartDao(db: AgriConnectDatabase): CartDao = db.cartDao()

    @Provides
    @Singleton
    fun provideNotificationDao(db: AgriConnectDatabase): NotificationDao = db.notificationDao()
}
