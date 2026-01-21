// Libraries
#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using namespace std;
using namespace std::filesystem;

// Structs
struct FileAnalysis
{
    string file_name;
    size_t line_count = 0;
    size_t word_count = 0;
    vector<pair<string, int>> common_words; // (word, frequency)
    size_t avg_word_length = 0;
    size_t char_count = 0;
    size_t vowel_count = 0;
    size_t consonant_count = 0;
};

// Function Prototypes
char check_tasks();
string get_string_input(const string& prompt);
void open_file_for_display(const string& file_path);
vector<path> get_text_files_in_directory(const path& directory_path);
vector<FileAnalysis> perform_file_analysis(const string& directory_path);
void report_results(const vector<FileAnalysis>& results, const string& report_path);

static bool is_vowel(char c)
{
    c = static_cast<char>(tolower(static_cast<unsigned char>(c)));
    return (c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u');
}

static string to_lower_copy(string s)
{
    for (char& c : s)
        c = static_cast<char>(tolower(static_cast<unsigned char>(c)));
    return s;
}

// Main Function
int main()
{
    try
    {
        const string root_path = "E:/Compiler Construction Lab/Compiler Construction/Lab2/";
        const char option = check_tasks();

        if (option == '3')
        {
            cout << "Exiting the program." << endl;
            return 0;
        }

        if (option == '1')
        {
            const string file_path = root_path + "Files/data.txt";
            open_file_for_display(file_path);
            return 0;
        }

        // option == '2'
        const string directory_path = get_string_input("Enter the folder path for analysis (Absolute): ");
        const string report_path = get_string_input("Enter the file path for report (Absolute): ");

        const vector<FileAnalysis> analysis_results = perform_file_analysis(directory_path);
        report_results(analysis_results, report_path);

        return 0;
    }
    catch (const exception& e)
    {
        cout << "Error occurred: " << e.what() << endl;
        return 1;
    }
}

char check_tasks()
{
    while (true)
    {
        cout << "Choose an option: " << endl;
        cout << "1. Read from file and Display" << endl;
        cout << "2. File Analysis" << endl;
        cout << "3. Exit" << endl;

        char option;
        cin >> option;
        cin.ignore(numeric_limits<streamsize>::max(), '\n');

        if (option == '1' || option == '2' || option == '3')
            return option;

        cout << "Invalid Option! Please try again." << endl;
    }
}

string get_string_input(const string& prompt)
{
    cout << prompt;
    string value;
    getline(cin, value);
    return value;
}

void open_file_for_display(const string& file_path)
{
    ifstream file_read(file_path, ios::in);
    if (!file_read)
    {
        cerr << "File could not be opened!" << endl;
        return;
    }

    cout << "Contents of the file are:\n\n";
    cout << file_read.rdbuf();
}

vector<path> get_text_files_in_directory(const path& directory_path)
{
    vector<path> files;

    try
    {
        for (const auto& entry : directory_iterator(directory_path))
        {
            if (is_regular_file(entry) && entry.path().extension() == ".txt")
                files.push_back(entry.path());
        }
    }
    catch (const exception& e)
    {
        cerr << "Error reading directory: " << e.what() << '\n';
    }

    return files;
}

vector<FileAnalysis> perform_file_analysis(const string& directory_path)
{
    vector<FileAnalysis> results;

    // Common stop-words (lowercase). Words are lowercased before filtering.
    const unordered_set<string> stop_words = {
        "the", "and", "in", "of", "on", "a", "an", "is", "it", "to", "for", "with",
        "at", "by", "from", "that", "this", "these", "those", "as", "be", "been",
        "are", "was", "were", "or", "but", "if", "then", "so", "because"
    };

    cout << "Performing file analysis on: " << directory_path << endl;

    const vector<path> text_files = get_text_files_in_directory(path(directory_path));

    for (const auto& file_path : text_files)
    {
        cout << "Found text file: " << file_path.filename().string() << endl;

        ifstream file_read(file_path, ios::in);
        if (!file_read)
        {
            cerr << "File could not be opened: " << file_path.string() << endl;
            continue;
        }

        FileAnalysis analysis;
        analysis.file_name = file_path.filename().string();

        unordered_map<string, int> word_freq;
        string line;

        size_t word_char_count = 0; // counts only characters that belong to words (letters/digits)
        string current_word;

        // Read file line-by-line and build words from letters/digits.
        while (getline(file_read, line))
        {
            analysis.line_count++;

            for (char c : line)
            {
                analysis.char_count++; // total characters seen (excluding newline)

                const unsigned char uc = static_cast<unsigned char>(c);

                if (isalpha(uc))
                {
                    current_word.push_back(c);
                    word_char_count++;

                    if (is_vowel(c))
                        analysis.vowel_count++;
                    else
                        analysis.consonant_count++;
                }
                else if (isdigit(uc))
                {
                    current_word.push_back(c);
                    word_char_count++;
                }
                else
                {
                    // Word boundary: finalize current_word if present
                    if (!current_word.empty())
                    {
                        string normalized = to_lower_copy(current_word);
                        if (stop_words.find(normalized) == stop_words.end())
                            word_freq[normalized]++;

                        analysis.word_count++;
                        current_word.clear();
                    }
                }
            }

            // End of line is also a boundary; finalize any trailing word
            if (!current_word.empty())
            {
                string normalized = to_lower_copy(current_word);
                if (stop_words.find(normalized) == stop_words.end())
                    word_freq[normalized]++;

                analysis.word_count++;
                current_word.clear();
            }
        }

        analysis.avg_word_length = (analysis.word_count == 0) ? 0 : (word_char_count / analysis.word_count);

        // Convert frequency map to a sortable vector and take most common words.
        analysis.common_words.assign(word_freq.begin(), word_freq.end());
        sort(analysis.common_words.begin(), analysis.common_words.end(),
             [](const pair<string, int>& a, const pair<string, int>& b)
             {
                 return a.second > b.second; // descending by frequency
             });

        results.push_back(analysis);
    }

    return results;
}

void report_results(const vector<FileAnalysis>& results, const string& report_path)
{
    ofstream file_output(report_path, ios::out);
    if (!file_output)
    {
        cerr << "Report file could not be created!" << endl;
        return;
    }

    const int top_n = 5;

    file_output << "Total Number of Files: " << results.size() << "\n";
    file_output << "{\n";

    for (const auto& analysis : results)
    {
        file_output << "  {\n";
        file_output << "    File Name: " << analysis.file_name << ",\n";
        file_output << "    Line Count: " << analysis.line_count << ",\n";
        file_output << "    Word Count: " << analysis.word_count << ",\n";

        file_output << "    Most Common Words: [";
        for (int i = 0; i < top_n && i < static_cast<int>(analysis.common_words.size()); i++)
        {
            file_output << "{\"" << analysis.common_words[i].first << "\"," << analysis.common_words[i].second << "}";
            if (i + 1 < top_n && i + 1 < static_cast<int>(analysis.common_words.size()))
                file_output << ",";
        }
        file_output << "],\n";

        file_output << "    Average Word Length: " << analysis.avg_word_length << ",\n";

        // Ratio is reported as consonants per vowel (avoid division by zero).
        const double ratio = (analysis.vowel_count == 0)
                                 ? 0.0
                                 : static_cast<double>(analysis.consonant_count) / static_cast<double>(analysis.vowel_count);

        file_output << "    Vowel to Consonant Ratio: 1 : " << ratio << ",\n";
        file_output << "    Consonant Count: " << analysis.consonant_count << ",\n";
        file_output << "    Character Count: " << analysis.char_count << "\n";
        file_output << "  },\n";

        cout << "Reporting analysis for file: " << analysis.file_name << endl;
    }

    file_output << "}\n";
    cout << "Report generated at: " << report_path << endl;
}
