import { Component, OnInit, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router'; 
import { TaskService } from '../../services/task';
import { CommentService } from '../../services/comment';

@Component({
  selector: 'app-project-detail',
  imports: [CommonModule, FormsModule],
  standalone: true,
  templateUrl: './project-detail.html',
  styleUrl: './project-detail.css',
})
export class ProjectDetail implements OnInit {
   // Store the project ID extracted from the URL
  projectId!: number;

  // Signal holding the list of tasks for this project
  tasks = signal<any[]>([]);

  // Form input variables for creating a new task
  newTaskTitle = '';
  newTaskDescription = '';
  searchTerm = '';
  selectedTask = signal<any | null>(null);
  comments = signal<any[]>([]);
  newCommentText = '';

  todoTasks = computed(() => this.tasks().filter(t => t.status === 'todo'));
  inProgressTasks = computed(() => this.tasks().filter(t => t.status === 'in-progress'));
  doneTasks = computed(() => this.tasks().filter(t => t.status === 'done'));

  constructor(
    private route: ActivatedRoute,    // Inject the URL Scanner
    private taskService: TaskService,  // Inject the Task API Service
    private router: Router,   
    private commentService: CommentService
  ) {}

  ngOnInit() {
    // 1. Read the ':id' parameter from the active route
    const idParam = this.route.snapshot.paramMap.get('id');
    this.projectId = Number(idParam);

    // 2. Automatically load the tasks for this project
    this.loadTasks();
  }

  onSearch() {
    this.loadTasks(); // Re-runs loadTasks with the current searchTerm!
  }


  loadTasks() {
    this.taskService.getTasks(this.projectId, this.searchTerm).subscribe({
      next: (data) => {
        this.tasks.set(data);
      },
      error: (err) => { console.error('Error fetching tasks:', err);
      // If project does not exist or user is unauthorized:
        if (err.status === 403 || err.status === 404) {
          alert("Project not found or you don't have permission to access it.");
          this.router.navigate(['/projects']); // Kick them back to safety!
        }
      }
    });
  }

  onAddTask() {
    if (!this.newTaskTitle.trim()) {
      alert('Please enter a task title');
      return;
    }

    // Notice: we attach this.projectId automatically!
    const payload = {
      title: this.newTaskTitle,
      description: this.newTaskDescription,
      project_id: this.projectId
    };

    this.taskService.createTask(payload).subscribe({
      next: (createdTask) => {
        // Clear the form
        this.newTaskTitle = '';
        this.newTaskDescription = '';
        // Refresh the tasks list on the screen
        this.loadTasks();
      },
      error: (err) => console.error('Error creating task:', err)
    });
  }


  // --- NEW: Method to update task status ---
  onMoveStatus(taskId: number, nextStatus: string, event?: Event) {

    if (event) {
      event.stopPropagation();
    }

    this.taskService.updateTaskStatus(taskId, nextStatus).subscribe({
      next: () => {
        this.loadTasks(); // Refresh the board so the card hops to its new column!
        if (this.selectedTask() && this.selectedTask().id === taskId) {
          this.selectedTask.update(t => ({ ...t, status: nextStatus }));
        }
      },
      error: (err) => console.error('Error updating task status:', err)
    });
  }

  selectTask(task: any) {
    this.selectedTask.set(task);
    this.loadComments(task.id);
  }

  closeTaskDetail() {
    this.selectedTask.set(null);
    this.comments.set([]);
    this.newCommentText = '';
  }

  loadComments(taskId: number) {
    this.commentService.getComments(taskId).subscribe({
      next: (data) => {
        this.comments.set(data);
      },
      error: (err) => console.error('Error fetching comments:', err)
    });
  }

  onAddComment() {
    if (!this.newCommentText.trim() || !this.selectedTask()) {
      return;
    }

    this.commentService.addComment(this.selectedTask().id, this.newCommentText.trim()).subscribe({
      next: () => {
        this.newCommentText = '';
        this.loadComments(this.selectedTask().id); // Reload comments to show the new one!
      },
      error: (err) => console.error('Error posting comment:', err)
    });
  }

  onDeleteTask(taskId: number, event: Event) {
    // Prevent opening the comments detail panel when clicking delete!
    event.stopPropagation();

    if (confirm('Are you sure you want to delete this task?')) {
      this.taskService.deleteTask(taskId).subscribe({
        next: () => {
          this.loadTasks(); // Reload the board

          // If the task was open in the details panel, close it!
          if (this.selectedTask() && this.selectedTask().id === taskId) {
            this.closeTaskDetail();
          }
        },
        error: (err) => console.error('Error deleting task:', err)
      });
    }
  }
}
