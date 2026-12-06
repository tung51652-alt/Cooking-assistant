package triangle;

public class Triangle {

    private int a, b, c;

    public Triangle(int a, int b, int c) {
        this.a = a;
        this.b = b;
        this.c = c;
    }

    public boolean isValid() {
        return a > 0 && b > 0 && c > 0
            && a + b > c
            && a + c > b
            && b + c > a;
    }

    public boolean isEquilateral() {
        return isValid() && a == b && b == c;
    }

    public boolean isScalene() {
        return isValid()
            && a != b && a != c && b != c;
    }

    public static void main(String[] args) {
        Triangle t=new Triangle(1, 2, 3);
        System.out.println(t.isValid());
    }
}
