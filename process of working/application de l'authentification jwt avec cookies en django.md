**introduction :**

	il ny'a pas de pré-configuration mais il y'a certains fonction et méthodes prédéfénies pour les utiliser dans la requete response

**types de cookies :**

&nbsp;	dans les cookies on a deux types principaux il se sont catégorisé selon la durée de vie :

		**cookies de session :**

&nbsp;			dans cette cookies ne s'efface que après la fermeture du navigateur ou lorsque il fait la déconnexion 

		**cookies persistant :**

&nbsp;			cette cookies son fermeture n'est lié que la durée fixée en paramétre lors de l'initialisation

&nbsp;	on peux catégoriser les cookies par la source cad qui a crée la cookies

		**first-party cookies :**

&nbsp;			cookies crée par le site ou vous entrer

		**third-party cookies:**

&nbsp;			se sont des cookies crée par des ads ou des choses comme ça et peuvent suivre vos activités même en d'autres site web

&nbsp;	

**implémentation du cookies au sein du drf avec le jwt :**

	lors de la création d'un cookies soit elle va être de session ou persistant on ne s'intéresse pas a la deusiéme catégorisation des cookies

&nbsp;	**cookies de session :**

		dans le drf les cookies de session se sont des cookies ou tu ne définit pas une valeur dans les paramétres **expires** et dans **max-age**

	**cookies persistant :**

		juste avec les cookies persistant tu va définir un de ces deux paramétres et alors cette cookie va rester alive jusqu'a cette durée se termine meme si le navigateur est 		fermer

