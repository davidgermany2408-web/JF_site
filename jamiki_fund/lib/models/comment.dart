class Comment {
  final String id;
  final String projectId;
  final String userId;
  final String userName;
  final String content;
  final DateTime createdAt;

  Comment({
    required this.id,
    required this.projectId,
    required this.userId,
    required this.userName,
    required this.content,
    required this.createdAt,
  });

  factory Comment.fromJson(Map<String, dynamic> json) {
    // Парсим дату и конвертируем в локальное время
    final dateString = json['created_at'] as String;
    DateTime dateTime;
    try {
      dateTime = DateTime.parse(dateString);
      // Если дата в UTC (заканчивается на Z), конвертируем в локальное время
      if (dateString.endsWith('Z') || dateString.contains('+00:00')) {
        dateTime = dateTime.toLocal();
      } else if (!dateTime.isUtc) {
        // Если дата уже в локальном времени, используем как есть
        dateTime = dateTime;
      } else {
        dateTime = dateTime.toLocal();
      }
    } catch (e) {
      // Если ошибка парсинга, используем текущее время
      dateTime = DateTime.now();
    }
    
    return Comment(
      id: json['id'] as String,
      projectId: json['project_id'] as String,
      userId: json['user_id'] as String,
      userName: json['user_name'] as String,
      content: json['content'] as String,
      createdAt: dateTime,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'project_id': projectId,
      'user_id': userId,
      'user_name': userName,
      'content': content,
      'created_at': createdAt.toIso8601String(),
    };
  }
}




