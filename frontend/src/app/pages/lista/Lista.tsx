import { KeyboardEventHandler, useCallback, useState } from 'react'

export const Lista = () => {

    interface IListaItem {
        title: string,
        isSelected: boolean

    }
    const [lista, setLista] = useState<IListaItem[]>([]);

    const handleInputKeyDown: KeyboardEventHandler<HTMLInputElement> = useCallback((e) => {
        if (e.key === 'Enter') {
            if (e.currentTarget.value.trim().length !== 0) {
                const value = e.currentTarget.value;
                e.currentTarget.value = '';

                setLista((oldValue) => {

                    if (oldValue.some((ListItem) => ListItem.title === value)) return oldValue;

                    return [...oldValue, {
                        title: value,
                        isSelected: false
                    }];
                });

            }
        }

    }, []);


    return (
        <div>
            <p>Lista </p>
            <p>{lista.filter(eachLista => eachLista.isSelected).length}</p>

            <input onKeyDown={handleInputKeyDown} />
            <ul>
                {lista.map((ListaItem, index) => {
                    return <li key={ListaItem.title}>
                        <input
                            type='checkbox'
                            checked={ListaItem.isSelected}
                            onChange={() => {
                                setLista((oldListaItem) => {
                                    return oldListaItem.map((oldListaItem, index2) => {
                                        const newIsSelected = index == index2 ? !oldListaItem.isSelected : oldListaItem.isSelected;
                                        return {
                                            ...oldListaItem,
                                            isSelected: newIsSelected
                                        }
                                    })
                                })
                            }
                            } />{ListaItem.title}
                    </li>;
                })}
            </ul>
        </div>
    );

}