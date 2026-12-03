using Android.App;
using Android.Content.PM;
using Avalonia.Android;
namespace FivePercent;
[Activity(Label="FivePercent",MainLauncher=true,Exported=true,ConfigurationChanges=ConfigChanges.Orientation|ConfigChanges.ScreenSize|ConfigChanges.UiMode)]
public class MainActivity:AvaloniaMainActivity<App> { }
