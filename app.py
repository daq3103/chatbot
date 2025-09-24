from rag import answer_rag


def main():
    question = "tôi đang học công nghệ thông tin và muốn học ra trường sớm hơn hiện tại thì bạn có thể lập kế hoạch đăng ký môn cho tôi để tôi học trong 3.5 năm được không?"
    print(answer_rag(question))


if __name__ == "__main__":
    main()


