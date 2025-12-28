import sys


def main():
    lines = []
    for line in sys.stdin:
        lines.append(line)
    
    A_line, B_line, pi_line = lines[:3]

    A_matrix = compile_matrix(A_line)
    B_matrix = compile_matrix(B_line)
    pi_matrix = compile_matrix(pi_line)
    #print(f' A matrix: {A_matrix} and B matrix {B_matrix} and pi matrix {pi_matrix}')

    state_prob = multiply_matrices(pi_matrix, A_matrix)
    #print(f' state prob {state_prob}')

    obser_prob = multiply_matrices(state_prob, B_matrix)
    print_output(obser_prob)


def print_output(matrix):
    out_string = ''
    out_string = str(len(matrix)) + ' ' + str(len(matrix[0])) + ' '
    i = 0
    while i < len(matrix[0]):
        out_string = out_string + str(matrix[0][i]) + ' '
        i += 1 
    print(out_string)
    #sys.stdout(out_string)

# only for 1 x N * N x N
def multiply_matrices(A, B):
    new_matrix = []
    new_line = []
    i = 0
    while i < len(B[0]):
        sum = 0
        j = 0
        while j < len(A[0]):
            sum += A[0][j] * B[j][i]
            j += 1
        new_line.append(sum)
        i += 1
    new_matrix.append(new_line)
    return new_matrix

    
def compile_matrix(input_line):
    matrix_list = [float(x) for x in input_line.split()]
    rows = int(matrix_list[0])
    columns = int(matrix_list[1])
    matrix = []
    for i in range(rows):
        temp_row = []
        for j in range(columns):
            temp_row.append(matrix_list[2 + i*columns + j])
        matrix.append(temp_row)
    
    return matrix
    




if __name__ == '__main__':

    main()