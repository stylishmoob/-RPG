import { useEffect, useState } from "react";
import { Link,useNavigate } from "react-router-dom";

import type { CategoryDataType, CategoryType } from "../types/api";

import styles from "../styles/category.module.css";

function Category() {
    const [categoryData,setCategoryData] = useState<CategoryDataType | null>(null);

    const [selectedCategoryId,setSelectedCategoryId] = useState<string | "">("");

    const navigate = useNavigate();

    const user_categories = categoryData?.user_categories ?? [];

    const master_categories=categoryData?.master_categories ?? [];

    const selectedExists = master_categories.some(
        (masterCategory) =>
            masterCategory.id === selectedCategoryId
    );

    const effectiveSelectedCategoryId =
        master_categories.length === 0
            ? ""
            : selectedExists
                ? selectedCategoryId
                : master_categories[0].id;

    useEffect(() => {
        async function fetchCategoryData(){
            try{
                const response  = await fetch("/api/category");
                if(response.status === 401){
                    navigate("/login");
                    return;
                }
                if(!response.ok){
                    throw new Error("データの取得に失敗しました");
                }
                const data = await response.json();
                setCategoryData(data);
            }catch(error){
                console.error(error);
            }
        }

        fetchCategoryData();
    },[navigate]);

    async function deleteCategory(category_id: string){
        try{
            const response = await fetch(`/api/category/${category_id}`,{
                method:"DELETE",
                })
                if(response.status === 401){
                    navigate("/login");
                    return;
                }
            
                if(!response.ok){
                    console.error("データの送信に失敗しました");
                    return;
                }

                const data: {
                    deleted_category_id: string;
                } = await response.json();

                setCategoryData((currentData) => {
                    if(!currentData){
                        return currentData;
                    }

                    return {
                        ...currentData,
                        user_categories: currentData.user_categories.filter(
                            (category) =>
                                category.id !== data.deleted_category_id
                        ),
                    };
                });
        }catch(error){
            console.error("通信エラー",error);
        }       
    }

    async function addCategory(master_category_id: string){
        try{
            const response = await fetch("/api/category/add",{
                method:"POST",
                headers:{
                    "Content-Type":"application/json",
                },
                body:JSON.stringify({
                    master_category_id: master_category_id,
                })
            })
                if(response.status === 401){
                    navigate("/login");
                    return;
                }

                if(!response.ok){
                    console.error("データの送信に失敗しました");
                    return;
                }

                const data: {
                    success: boolean;
                    user_category: CategoryType;
                } = await response.json();

                const userCategory = data.user_category;

                setCategoryData((currentData) => {
                    if(!currentData){
                        return currentData;
                    }

                    const alreadyExists = currentData.user_categories.some(
                        (category) =>
                            category.id === userCategory.id
                    );

                    if(alreadyExists){
                        return currentData;
                    }

                    return {
                        ...currentData,
                        user_categories:[
                            ...currentData.user_categories,
                            userCategory,
                        ],
                    };
                });
            }catch(error){
                console.error(error);
            }
        }

    return (
        <div className={styles.page}>
            <div className={styles.categoryMain}>
                <h1>カテゴリー管理</h1>

                <div className={styles.categoryLeft}>
                    <div className={styles.categoryLeftInner}>
                        <h2>カテゴリー一覧</h2>

                        <div className={styles.categoryAll}>
                            <div className={styles.categoryAllInner}>
                                <table aria-label="ユーザーカテゴリー一覧">
                                    <tbody>
                                        {user_categories.map((category) => (
                                            <tr key={category.id}>
                                                <td>{category.name}</td>
                                                <td>
                                                    <button
                                                        className={styles.deleteButton}
                                                        onClick={() =>
                                                            deleteCategory(category.id)
                                                        }
                                                    >
                                                        削除
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>

                <div className={styles.categoryRight}>
                    <div className={styles.categoryRightInner}>
                        <h2>カテゴリー追加</h2>

                        <div className={styles.categoryAdd}>
                            <div className={styles.categoryAddInner}>
                                <select
                                    aria-label="追加するカテゴリー"
                                    className={styles.addSelect}
                                    value={effectiveSelectedCategoryId}
                                    onChange={(e) =>
                                        setSelectedCategoryId((e.target.value))
                                    }
                                >
                                    {master_categories.map((masterCategory) => (
                                        <option
                                            key={masterCategory.id}
                                            value={masterCategory.id}
                                        >
                                            {masterCategory.name}
                                        </option>
                                    ))}
                                </select>

                                <button
                                    aria-label="カテゴリー追加"
                                    className={styles.addButton}
                                    disabled={effectiveSelectedCategoryId === ""}
                                    onClick={() => {
                                        if(effectiveSelectedCategoryId === ""){
                                            return;
                                        }

                                        addCategory(effectiveSelectedCategoryId);
                                    }}
                                >
                                    追加
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                <div className={styles.categoryHome}>
                    <div className={styles.categoryHomeInner}>
                        <Link to="/">ホームへ</Link>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default Category;
