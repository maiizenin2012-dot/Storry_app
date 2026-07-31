from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
import urllib.request
import json

# Main app background color (Pure White)
Window.clearcolor = (1, 1, 1, 1)

# Custom class for baby pink rounded buttons
class PinkButton(Button):
    def __init__(self, **kwargs):
        super(PinkButton, self).__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.color = (1, 1, 1, 1)
        self.bold = True
        with self.canvas.before:
            Color(1.0, 0.71, 0.76, 1) # Baby Pink Color
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[15])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# Custom class for story cards similar to C.AI UI
class StoryCard(BoxLayout):
    def __init__(self, title, content, **kwargs):
        super(StoryCard, self).__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 140
        self.padding = 15
        self.spacing = 5
        
        with self.canvas.before:
            Color(1.0, 0.92, 0.95, 1) # Light Pink Background for the card
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[20])
        self.bind(pos=self.update_rect, size=self.update_rect)
        
        t_label = Label(text=f"[b]{title}[/b]", markup=True, size_hint_y=None, height=30, color=(0.8, 0.3, 0.4, 1))
        
        c_label = Label(text=content, color=(0.3, 0.3, 0.3, 1), valign='top')
        # Ensure text stays within the bounds of the label
        c_label.bind(size=lambda s, w: setattr(s, 'text_size', (w[0], w[1]))) 
        
        self.add_widget(t_label)
        self.add_widget(c_label)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# 1. Login Screen
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super(LoginScreen, self).__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        layout.add_widget(Label(size_hint_y=None, height=50))
        
        header = Label(text='[b]Welcome to FantasyStories[/b]', markup=True, font_size=24, size_hint_y=None, height=50, color=(1.0, 0.6, 0.7, 1))
        
        self.username_input = TextInput(
            hint_text='Username', size_hint_y=None, height=50,
            background_normal='', background_color=(0.95, 0.95, 0.95, 1),
            foreground_color=(0.2, 0.2, 0.2, 1), hint_text_color=(0.6, 0.6, 0.6, 1), multiline=False
        )
        
        self.password_input = TextInput(
            hint_text='Password', password=True, size_hint_y=None, height=50,
            background_normal='', background_color=(0.95, 0.95, 0.95, 1),
            foreground_color=(0.2, 0.2, 0.2, 1), hint_text_color=(0.6, 0.6, 0.6, 1), multiline=False
        )
        
        login_btn = PinkButton(text='Login', size_hint_y=None, height=50)
        login_btn.bind(on_press=self.do_login)
        
        self.status_label = Label(text='', size_hint_y=None, height=30, color=(0.9, 0.2, 0.2, 1))
        
        layout.add_widget(header)
        layout.add_widget(self.username_input)
        layout.add_widget(self.password_input)
        layout.add_widget(login_btn)
        layout.add_widget(self.status_label)
        layout.add_widget(Label())
        
        self.add_widget(layout)

    def do_login(self, instance):
        if not self.username_input.text or not self.password_input.text:
            self.status_label.text = "Please enter username and password!"
        else:
            self.status_label.text = ""
            self.username_input.text = ""
            self.password_input.text = ""
            self.manager.current = 'add_screen'

# 2. Add New Story Screen
class AddStoryScreen(Screen):
    def __init__(self, **kwargs):
        super(AddStoryScreen, self).__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        header = Label(text='[b]Create New Story[/b]', markup=True, font_size=22, size_hint_y=None, height=40, color=(0.4, 0.4, 0.4, 1))
        
        self.title_input = TextInput(
            hint_text='Story Title', size_hint_y=None, height=50,
            background_normal='', background_color=(0.95, 0.95, 0.95, 1),
            foreground_color=(0.2, 0.2, 0.2, 1), hint_text_color=(0.6, 0.6, 0.6, 1)
        )
        
        self.content_input = TextInput(
            hint_text='Write your story here...', size_hint_y=None, height=220,
            background_normal='', background_color=(0.95, 0.95, 0.95, 1),
            foreground_color=(0.2, 0.2, 0.2, 1), hint_text_color=(0.6, 0.6, 0.6, 1)
        )
        
        submit_btn = PinkButton(text='Send Story', size_hint_y=None, height=50)
        submit_btn.bind(on_press=self.send_story)
        
        # View stories button in light grey to differentiate it
        view_btn = Button(text='View All Stories', size_hint_y=None, height=50, background_normal='', background_color=(0.85, 0.85, 0.85, 1), color=(0.3, 0.3, 0.3, 1), bold=True)
        view_btn.bind(on_press=self.go_to_view)
        
        logout_btn = Button(text='Logout', size_hint_y=None, height=40, background_normal='', background_color=(1, 0.9, 0.9, 1), color=(0.8, 0.3, 0.3, 1))
        logout_btn.bind(on_press=self.logout)
        
        self.status_label = Label(text='', size_hint_y=None, height=30, color=(0.3, 0.8, 0.3, 1))
        
        layout.add_widget(header)
        layout.add_widget(self.title_input)
        layout.add_widget(self.content_input)
        layout.add_widget(submit_btn)
        layout.add_widget(view_btn)
        layout.add_widget(logout_btn)
        layout.add_widget(self.status_label)
        
        self.add_widget(layout)

    def send_story(self, instance):
        title = self.title_input.text
        content = self.content_input.text
        
        if not title or not content:
            self.status_label.color = (0.9, 0.3, 0.3, 1)
            self.status_label.text = "Please fill in all fields!"
            return
            
        url = "https://fantasystories-default-rtdb.firebaseio.com/stories.json"
        story_data = {"title": title, "content": content}
        
        try:
            data = json.dumps(story_data).encode('utf-8')
            req = urllib.request.Request(url, data=data, method='POST')
            req.add_header('Content-Type', 'application/json')
            
            with urllib.request.urlopen(req) as response:
                self.status_label.color = (0.3, 0.8, 0.3, 1)
                self.status_label.text = "Story successfully sent!"
                self.title_input.text = ""
                self.content_input.text = ""
        except Exception as e:
            self.status_label.color = (0.9, 0.3, 0.3, 1)
            self.status_label.text = "An error occurred while sending."

    def go_to_view(self, instance):
        self.status_label.text = ""
        self.manager.current = 'view_screen'
        
    def logout(self, instance):
        self.status_label.text = ""
        self.manager.current = 'login_screen'

# 3. View and Read Stories Screen
class ViewStoriesScreen(Screen):
    def __init__(self, **kwargs):
        super(ViewStoriesScreen, self).__init__(**kwargs)
        
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        back_btn = Button(text='< Back to Add Story', size_hint_y=None, height=50, background_normal='', background_color=(0.85, 0.85, 0.85, 1), color=(0.3, 0.3, 0.3, 1), bold=True)
        back_btn.bind(on_press=self.go_back)
        self.layout.add_widget(back_btn)
        
        self.scroll = ScrollView()
        self.stories_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=15)
        self.stories_layout.bind(minimum_height=self.stories_layout.setter('height'))
        
        self.scroll.add_widget(self.stories_layout)
        self.layout.add_widget(self.scroll)
        
        self.add_widget(self.layout)

    def on_enter(self):
        self.stories_layout.clear_widgets()
        url = "https://fantasystories-default-rtdb.firebaseio.com/stories.json"
        
        try:
            req = urllib.request.Request(url, method='GET')
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode('utf-8'))
                if data:
                    for story_id, story_info in data.items():
                        title = story_info.get('title', 'No Title')
                        content = story_info.get('content', 'No Content')
                        
                        # Using the custom StoryCard here
                        card = StoryCard(title=title, content=content)
                        self.stories_layout.add_widget(card)
                else:
                    self.stories_layout.add_widget(Label(text="No stories found.", color=(0.4, 0.4, 0.4, 1)))
        except Exception as e:
            self.stories_layout.add_widget(Label(text="Failed to load stories.", color=(0.9, 0.3, 0.3, 1)))

    def go_back(self, instance):
        self.manager.current = 'add_screen'

class StoryApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login_screen'))
        sm.add_widget(AddStoryScreen(name='add_screen'))
        sm.add_widget(ViewStoriesScreen(name='view_screen'))
        return sm

if __name__ == '__main__':
    StoryApp().run()
         