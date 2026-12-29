package com.couponcare.app;
import android.content.Context;
import okhttp3.*;
public class ApiClient {
 public static final String BASE="http://10.0.2.2:5000/api";
 private final OkHttpClient client=new OkHttpClient();
 public void post(Context c,String path,String json,Callback cb){Request.Builder b=new Request.Builder().url(BASE+path).post(RequestBody.create(json,MediaType.parse("application/json")));String t=c.getSharedPreferences("couponcare",Context.MODE_PRIVATE).getString("token","");if(!t.isEmpty())b.header("Authorization","Bearer "+t);client.newCall(b.build()).enqueue(cb);}
 public void get(Context c,String path,Callback cb){Request.Builder b=new Request.Builder().url(BASE+path);String t=c.getSharedPreferences("couponcare",Context.MODE_PRIVATE).getString("token","");if(!t.isEmpty())b.header("Authorization","Bearer "+t);client.newCall(b.build()).enqueue(cb);}
}
