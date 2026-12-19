import type { Lang } from '../lib/i18n'

interface Topic { title: string; questions: string[] }
interface HomeText {
  brand: string; navTopics: string; navFinder: string
  title: string; lead: string; ask: string; askButton: string; tryLabel: string; tries: string[]
  slipLabel: string; slipQuestion: string; slipTitle: string; slipRows: [string, string][]; slipSource: string
  topicsTitle: string; topics: Topic[]
  finderTitle: string; finderLead: string; branch: string; atm: string; finderPlaceholder: string
  routing: string; code: string; phone: string; related: string; map: string
  loading: string; none: string; failed: string; showing: (n: number, total: number) => string; more: string
  trustTitle: string; trust: [string, string][]
  notice: string; official: string; hotline: string
}

export const HOME: Record<Lang, HomeText> = {
  en: {
    brand: 'Sonali Finance Assistant', navTopics: 'Topics', navFinder: 'Branches and ATMs',
    title: 'Ask about Sonali Bank in your own words',
    lead: 'Accounts, loans, cards, branches and ATMs. Write in Bangla, English or Banglish, and see the source of every answer.',
    ask: 'What do you want to know?', askButton: 'Ask', tryLabel: 'Try',
    tries: ['personal loan er jonno ki ki kagoj lagbe', 'Routing number of Bagerhat branch', 'Who are you?'],
    slipLabel: 'Example answer', slipQuestion: 'How much do I need to open a savings account?', slipTitle: 'Savings Account',
    slipRows: [['Minimum initial deposit', 'BDT 1,000'], ['Joint account', 'Allowed'], ['e-KYC', 'e-Sheba app or branch']],
    slipSource: 'Source: Deposit Accounts, sonalibank.com.bd',
    topicsTitle: 'Start with a question',
    topics: [
      { title: 'Accounts', questions: ['What is the minimum initial deposit to open a savings account?', 'What is the minimum deposit for a school banking account?'] },
      { title: 'Loans', questions: ['What is the maximum personal loan amount and tenure?', 'How much can I borrow with a nano loan?'] },
      { title: 'Digital and cards', questions: ['What is Sonali e-Wallet?', 'What can I do with a debit card?'] },
      { title: 'Branches and ATMs', questions: ['Where are the ATMs in Dhaka?', 'What is the phone number of Bagerhat branch?'] },
    ],
    finderTitle: 'Find a branch or ATM', finderLead: 'Search by name, district, branch code or routing number.',
    branch: 'Branches', atm: 'ATMs', finderPlaceholder: 'For example: Sylhet',
    routing: 'Routing', code: 'Code', phone: 'Phone', related: 'Branch', map: 'Open map',
    loading: 'Searching…', none: 'Nothing matches that search. Try a district name or a shorter word.',
    failed: 'The directory could not be loaded. Check that the backend is running, then search again.',
    showing: (n, total) => `Showing ${n} of ${total.toLocaleString('en')}`, more: 'Show more',
    trustTitle: 'Before you rely on an answer',
    trust: [
      ['Answers come from stored bank information', 'If the information is not in the knowledge base, the assistant says so and gives the hotline.'],
      ['It cannot see your account', 'No balance, statement or transaction. Never type a PIN, OTP or password.'],
      ['Rates and charges can change', 'Open the source under the answer, or call 16639, before you decide.'],
    ],
    notice: 'This is not the official website of Sonali Bank PLC. It is an internship project built on public information. Please confirm rates, charges and rules with the bank.',
    official: 'Official website', hotline: 'Bank hotline 16639',
  },
  bn: {
    brand: 'সোনালী ফাইন্যান্স অ্যাসিস্ট্যান্ট', navTopics: 'বিষয়', navFinder: 'শাখা ও এটিএম',
    title: 'সোনালী ব্যাংক নিয়ে প্রশ্ন করুন, নিজের ভাষায়',
    lead: 'হিসাব, ঋণ, কার্ড, শাখা ও এটিএম। বাংলা, ইংরেজি বা বাংলিশে লিখুন, প্রতিটি উত্তরের সূত্র দেখে নিন।',
    ask: 'আপনি কী জানতে চান?', askButton: 'জিজ্ঞাসা', tryLabel: 'যেমন',
    tries: ['পার্সোনাল লোনের জন্য কী কী কাগজপত্র লাগে?', 'বাগেরহাট শাখার রাউটিং নম্বর কত?', 'তুমি কে?'],
    slipLabel: 'উত্তরের নমুনা', slipQuestion: 'সঞ্চয়ী হিসাব খুলতে কত টাকা লাগে?', slipTitle: 'সঞ্চয়ী হিসাব',
    slipRows: [['সর্বনিম্ন প্রাথমিক জমা', '১,০০০ টাকা'], ['যৌথ হিসাব', 'খোলা যায়'], ['ই-কেওয়াইসি', 'ই-সেবা অ্যাপ বা শাখা']],
    slipSource: 'সূত্র: Deposit Accounts, sonalibank.com.bd',
    topicsTitle: 'একটি প্রশ্ন দিয়ে শুরু করুন',
    topics: [
      { title: 'হিসাব', questions: ['সঞ্চয়ী হিসাব খুলতে সর্বনিম্ন কত টাকা লাগে?', 'স্কুল ব্যাংকিং হিসাবে সর্বনিম্ন জমা কত?'] },
      { title: 'ঋণ', questions: ['পার্সোনাল লোনের জন্য কী কী কাগজপত্র লাগে?', 'ন্যানো লোনের সর্বোচ্চ পরিমাণ কত?'] },
      { title: 'ডিজিটাল ও কার্ড', questions: ['ই-ওয়ালেট কী?', 'ডেবিট কার্ডের সুবিধা কী?'] },
      { title: 'শাখা ও এটিএম', questions: ['ঢাকায় এটিএম কোথায় আছে?', 'বাগেরহাট শাখার ফোন নম্বর কত?'] },
    ],
    finderTitle: 'শাখা বা এটিএম খুঁজুন', finderLead: 'নাম, জেলা, শাখা কোড বা রাউটিং নম্বর দিয়ে খুঁজুন।',
    branch: 'শাখা', atm: 'এটিএম', finderPlaceholder: 'যেমন: সিলেট',
    routing: 'রাউটিং', code: 'কোড', phone: 'ফোন', related: 'শাখা', map: 'ম্যাপ দেখুন',
    loading: 'খোঁজা হচ্ছে…', none: 'কিছু পাওয়া যায়নি। জেলার নাম বা ছোট শব্দ দিয়ে চেষ্টা করুন।',
    failed: 'তালিকা লোড হয়নি। ব্যাকএন্ড চালু আছে কি না দেখে আবার খুঁজুন।',
    showing: (n, total) => `${total.toLocaleString('bn-BD')}টির মধ্যে ${n.toLocaleString('bn-BD')}টি`, more: 'আরও দেখুন',
    trustTitle: 'উত্তরের ওপর নির্ভর করার আগে',
    trust: [
      ['উত্তর আসে সংরক্ষিত ব্যাংক তথ্য থেকে', 'তথ্য না থাকলে সহায়ক সেটাই জানায় এবং হটলাইন নম্বর দেয়।'],
      ['আপনার অ্যাকাউন্ট দেখা যায় না', 'ব্যালেন্স, স্টেটমেন্ট বা লেনদেন নয়। পিন, ওটিপি বা পাসওয়ার্ড কখনো লিখবেন না।'],
      ['হার ও চার্জ বদলাতে পারে', 'সিদ্ধান্তের আগে উত্তরের নিচের সূত্র দেখুন অথবা ১৬৬৩৯ নম্বরে কল করুন।'],
    ],
    notice: 'এটি সোনালী ব্যাংক পিএলসির অফিসিয়াল ওয়েবসাইট নয়। উন্মুক্ত তথ্য দিয়ে তৈরি একটি ইন্টার্নশিপ প্রকল্প। সুদের হার, চার্জ ও নিয়ম ব্যাংক থেকে নিশ্চিত হয়ে নিন।',
    official: 'অফিসিয়াল ওয়েবসাইট', hotline: 'ব্যাংকের হটলাইন ১৬৬৩৯',
  },
}
