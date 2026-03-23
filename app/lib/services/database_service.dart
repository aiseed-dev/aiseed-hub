import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart' as p;

class DatabaseService {
  static Database? _db;

  static Future<Database> get db async {
    if (_db != null) return _db!;
    final dbPath = await getDatabasesPath();
    _db = await openDatabase(
      p.join(dbPath, 'aiseed_hub.db'),
      version: 1,
      onCreate: (db, version) async {
        await db.execute('''
          CREATE TABLE session (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
          )
        ''');
        await db.execute('''
          CREATE TABLE cached_makers (
            maker_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            avatar_url TEXT,
            region TEXT,
            category TEXT,
            site_url TEXT NOT NULL,
            follower_count INTEGER DEFAULT 0,
            products_json TEXT,
            cached_at INTEGER NOT NULL
          )
        ''');
        await db.execute('''
          CREATE TABLE cached_feed (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            maker_id TEXT NOT NULL,
            maker_name TEXT NOT NULL,
            maker_avatar TEXT,
            title TEXT NOT NULL,
            excerpt TEXT,
            url TEXT,
            thumbnail TEXT,
            date TEXT,
            published_at TEXT,
            cached_at INTEGER NOT NULL
          )
        ''');
      },
    );
    return _db!;
  }

  // --- Session ---

  static Future<void> setSession(String key, String value) async {
    final d = await db;
    await d.insert('session', {'key': key, 'value': value},
        conflictAlgorithm: ConflictAlgorithm.replace);
  }

  static Future<String?> getSession(String key) async {
    final d = await db;
    final rows = await d.query('session', where: 'key = ?', whereArgs: [key]);
    if (rows.isEmpty) return null;
    return rows.first['value'] as String;
  }

  static Future<void> deleteSession(String key) async {
    final d = await db;
    await d.delete('session', where: 'key = ?', whereArgs: [key]);
  }

  static Future<void> clearAll() async {
    final d = await db;
    await d.delete('session');
    await d.delete('cached_makers');
    await d.delete('cached_feed');
  }
}
