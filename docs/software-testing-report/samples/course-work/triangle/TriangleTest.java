package triangle;

import static org.junit.Assert.*;

import org.junit.Before;
import org.junit.Test;
import org.junit.jupiter.api.BeforeEach;

public class TriangleTest {


    //testcase 013- 014
    @Test
    public void testValidTriangle() {
        Triangle t = new Triangle(3, 4, 5);

        assertTrue(t.isValid());

        t=new Triangle(1, 1, 1);
        
        assertTrue(t.isValid());

    }

    //testcase 001 - 012
    @Test
    public void testInvalidTriangle() {
        int[][] cases={
            {1,2,3},
            {1,2,4},
            {-1,1,1},
            {0,1,1}
        };
        Triangle t;
        for(int[] i:cases){
            for(int j=0;j<3;j++){
                t=new Triangle(i[j], i[(j+1)%3], i[(j+2)%3]);
                assertFalse(t.isValid());
            }
        }

    }

    //testcase 015 - 019
    @Test
    public void testEquilateral() {
        

        int[] cases={4,5,5};
        Triangle t=new Triangle(5, 5, 5);
        assertTrue(t.isEquilateral());
        for(int i=0;i<3;i++){
            t=new Triangle(cases[i], cases[(i+1)%3], cases[(i+2)%3]);
            assertFalse(t.isEquilateral());
            
        }

        int[] cases2={-2,-3,-3};
        t=new Triangle(-3, -3, -3);
        assertFalse(t.isEquilateral());
        for(int i=0;i<3;i++){
            t=new Triangle(cases2[i], cases2[(i+1)%3], cases2[(i+2)%3]);
            assertFalse(t.isEquilateral());
        }


    }

    //testcase 020 - 026

    @Test
    public void testScalene() {
        
        int[] cases={4,5,5};
        Triangle t;
        for(int i=0;i<3;i++){
            t=new Triangle(cases[i], cases[(i+1)%3], cases[(i+2)%3]);
            assertFalse(t.isScalene());
            
        }

        int[] cases2={-2,-3,-3};
        for(int i=0;i<3;i++){
            t=new Triangle(cases2[i], cases2[(i+1)%3], cases2[(i+2)%3]);
            assertFalse(t.isScalene());
        }

        assertTrue(new Triangle(3, 4, 5).isScalene());
        
        assertFalse(new Triangle(1, 2, 3).isScalene());
        assertTrue(new Triangle(2, 3, 4).isScalene());
        assertFalse(new Triangle(1, 1, 1).isScalene());


    }

}
