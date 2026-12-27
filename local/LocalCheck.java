import com.example.demo.Greeting;
public class LocalCheck {
    public static void main(String[] args) {
        if (!Greeting.hello().equals("Hello from Spring Boot!")) throw new AssertionError("Unexpected greeting");
        System.out.println("PASS: Greeting.hello()");
        System.out.println("Response: " + Greeting.hello());
    }
}
