export const cities =
  "Mumbai Delhi Bengaluru Hyderabad Ahmedabad Chennai Kolkata Pune Jaipur Surat Lucknow Kanpur Nagpur Indore Thane Bhopal Visakhapatnam Patna Vadodara Ghaziabad Ludhiana Agra Nashik Faridabad Meerut Rajkot Varanasi Srinagar Aurangabad Dhanbad Amritsar Prayagraj Ranchi Howrah Coimbatore Jabalpur Gwalior Vijayawada Jodhpur Madurai Raipur Kota Dehradun Guwahati Chandigarh Solapur Hubballi Bareilly Moradabad Mysuru Gurugram Aligarh Jalandhar Tiruchirappalli Bhubaneswar Salem Warangal Guntur Bhiwandi Saharanpur Gorakhpur Bikaner Amravati Noida Jamshedpur Bhilai Cuttack Firozabad Kochi Nellore Bhavnagar Durgapur Asansol Rourkela Nanded Kolhapur Ajmer Akola Jamnagar Ujjain Siliguri Jhansi Jammu Mangaluru Erode Belagavi Udaipur Haridwar Shimla Panaji".split(" ");

export const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export const start = {
  account_id: "demo-001",
  TransactionAmount: 640,
  user_avg_transaction_amount: 700,
  AccountBalance: 24000,
  Location: "Dehradun",
  user_primary_location: "Dehradun",
  transaction_hour: 14,
  transaction_day_of_week: 2,
  LoginAttempts: 1,
  TransactionDuration: 45,
  TransactionType: "Debit",
  Channel: "Online",
  CustomerAge: 27,
  CustomerOccupation: "Designer",
  user_transaction_count: 12,
};

export const examples = [
  { name: "Normal shopping", values: {} },
  {
    name: "3 am, new city",
    values: {
      account_id: "demo-002",
      TransactionAmount: 2900,
      Location: "Kochi",
      transaction_hour: 3,
      LoginAttempts: 6,
    },
  },
  {
    name: "Almost all the money",
    values: {
      account_id: "demo-003",
      TransactionAmount: 22500,
      TransactionDuration: 6,
    },
  },
];

export const rupees = (n) =>
  "₹" + Number(n ?? 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });

export const clock = (h) => `${h % 12 || 12} ${h < 12 ? "am" : "pm"}`;

// The two values the customer should not have to work out.
export const complete = (form) => ({
  ...form,
  deviation_from_user_avg:
    Math.round(
      (form.TransactionAmount - form.user_avg_transaction_amount) * 100,
    ) / 100,
  is_unusual_location:
    form.Location === form.user_primary_location ? "False" : "True",
});
