import pymysql

try:
    conn = pymysql.connect(host='localhost', port=3307, user='traceback', password='traceback', database='traceback')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM flyway_schema_history WHERE success = 0")
    failed_migrations = cursor.fetchall()
    print("失败的迁移记录:", failed_migrations)
    
    cursor.execute("DELETE FROM flyway_schema_history WHERE success = 0")
    conn.commit()
    print("已删除失败的迁移记录")
    
    conn.close()
except Exception as e:
    print(f"错误: {e}")
