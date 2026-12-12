package com.agriconnect.data.local

import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import android.content.Context
import com.agriconnect.data.local.dao.CartDao
import com.agriconnect.data.local.dao.NotificationDao
import com.agriconnect.data.local.dao.ProductDao
import com.agriconnect.data.local.entities.CartEntity
import com.agriconnect.data.local.entities.NotificationEntity
import com.agriconnect.data.local.entities.ProductEntity

@Database(
    entities = [
        ProductEntity::class,
        CartEntity::class,
        NotificationEntity::class,
    ],
    version = 1,
    exportSchema = false,
)
abstract class AgriConnectDatabase : RoomDatabase() {

    abstract fun productDao(): ProductDao
    abstract fun cartDao(): CartDao
    abstract fun notificationDao(): NotificationDao

    companion object {
        const val DATABASE_NAME = "agri_connect.db"
    }
}
