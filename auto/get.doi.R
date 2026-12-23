#install.packages("rcrossref")
#install.packages("rorcid")

rm(list=ls())

dir.create("cache/", recursive = TRUE)

source("auto/lib.R")
stfile = "~/.scopus_token"
if (file.exists(stfile)) {
  scopus_token = readLines(stfile)
} else {
  scopus_token = Sys.getenv("SCOPUS_TOKEN")
}

if (scopus_token == "") stop("No token")

# Role table. `cml` column = role in the group (second entry of the `cml:` list
# of the person's page): lead, postdoc, phd, masters, honours, alumni-postdoc,
# alumni-phd, alumni. See data/people_roles.yaml and the people section of
# README.md. Values in a people file without `auto_data: yes` take precedence
# over this table.
tab=read.csv(na.strings = "NA", stringsAsFactors = FALSE,quote = '"',strip.white = TRUE, textConnection('
id,                      scopus_id,                  orcid,             cml
"T Mitchell",            "57191284046",              "0000-0001-6618-0532", lead
"C Leonardi",            "25646377900",              "0000-0001-8596-9125", lead
"D Sashko",              "57305346800",              "0000-0002-3154-1083", postdoc
"J Abraham",             NA,                         "0000-0002-2988-6824", postdoc
"N Paraskevas",          NA,                         "0009-0008-2158-8153", phd
"X Yao",                 NA,                         NA,                    phd
"E Turner",              NA,                         "0009-0002-0888-1351", phd
"G Balasubramanian",     NA,                         NA,                    phd
"N Di Vaira",            "57215219080",              "0000-0002-1302-4859", alumni-postdoc
"L Laniewski-Wollk",     "56719775800",              "0000-0002-3026-5881", alumni-postdoc
"R Reisabadi",           "36731631700",              NA,                    alumni-postdoc
"A Roslin",              "56786451900",              NA,                    alumni-postdoc
"B Hill",                "57215223391",              NA,                    alumni-phd
"S Brennand",            NA,                         "0000-0003-4121-0218", alumni-phd
"J McCullough",          "57611788200,57192239242",  NA,                    alumni-phd
"D Wang",                "57200546044",              "0000-0002-2804-4369", alumni-phd
'))
tab$scopus_id = strsplit(tab$scopus_id,",")
scopus_id_map = id_map("scopus_id")
orcid_map = id_map("orcid")

ids = do.call(c, tab$scopus_id)
ids = ids[!is.na(ids)]  # members without a Scopus ID yet
works = NULL
fn = "cache/works.Rdata"

if (file.exists(fn)) load(fn)
sel = setdiff(ids, names(works))
works[sel] = lapply(sel, function(id) {
  cat(scopus_id_map[[id]]," (",id,")\n", sep="")
  ret = scopus_works(id)
})
save(works,file=fn)

tmp = do.call(c, works)
tmp = tmp[!duplicated(pull_links(tmp, "self"))]
works_tab = data.frame(title=pull_value(tmp, 'dc:title'),
                       doi=pull_value(tmp, 'prism:doi'),
                       url=pull_links(tmp, "self"),
                       ft_url=pull_links(tmp, "full-text"),
                       type=pull_value(tmp, 'subtypeDescription'),
                       stringsAsFactors = FALSE)

works_full = NULL
fn = "cache/works_full.Rdata"

if (file.exists(fn)) load(fn)
sel = setdiff(works_tab$url, names(works_full))
works_full[sel] = lapply(sel, function(url) {
  print(url)
  ret = scopus_json(paste0(url,"?view=FULL"))
  if (! "authors" %in% names(ret)) {
    print(attr(ret,"headers"))
    stop("'authors' not in json")
  }
  ret
})
save(works_full, file=fn)

works_tab$cite = as.numeric(sapply(works_full, function(x) x$coredata$`citedby-count`))
plot(seq(0,1,len=length(works_tab$cite)),cumsum(sort(works_tab$cite,dec=TRUE))/sum(works_tab$cite), ylim=c(0,1))
works_tab[order(works_tab$cite,decreasing = TRUE)[1:20],]

sel = (!is.na(works_tab$doi)) & duplicated(works_tab$doi)
other_tab = works_tab[sel,,drop=FALSE]
works_tab = works_tab[!sel,,drop=FALSE]
works_tab$other_url = lapply(works_tab$doi, function(doi) other_tab$url[which(other_tab$doi == doi)])

cml_people = tab$id[tab$cml != "no"]

works_ids = lapply(works_full[works_tab$url], function(x) sapply(x$authors$author,gen_id))
sel = sapply(works_ids, function(x) any(x %in% cml_people))
tmp = works_tab
tmp$authors = sapply(works_ids, paste, collapse=", ")
tmp$date = sapply(works_full[works_tab$url], function(x) x$coredata$`prism:coverDate`)
tmp = tmp[sel,]
sel = !is.na(tmp$doi)
tmp = tmp[sel,]


# auto/cat.txt: one line per publication by a group member. Mark the second
# column with X (instead of _) to list it on the group's Publications page.
if (file.exists("auto/cat.txt")) {
  ret = read.table("auto/cat.txt", comment.char = "#")[,1:2]
  names(ret) = c("doi","cml")
  ret$cml = ret$cml != "_"
  tmp = merge(tmp, ret, by= "doi",all.x=TRUE)
  tmp$cml[is.na(tmp$cml)] = FALSE
} else {
  tmp$cml = FALSE
}
l = paste0(sprintf("%-40s %s  ", tmp$doi, ifelse(tmp$cml,"X","_")), "# ",tmp$date, " ",tmp$authors, " -- ", tmp$title)
l = l[order(tmp$doi)]
writeLines(l, "auto/cat.txt")

cml_pub = tmp$doi[tmp$cml]

#ret = lapply(works_full, function(x) {
ret = lapply(seq_len(nrow(works_tab)), function(k) {
  x = works_full[[ works_tab$url[k] ]]
  other_url = works_tab$other_url[[k]]
  pub_type = works_tab$type[k]
  cat(scopus_links(x$coredata)$self, x$coredata$`prism:doi`,"...\n")
  data = list(
    doi=x$coredata$`prism:doi`,
    title=x$coredata$`dc:title`,
    authors=sapply(x$authors$author,gen_id),
    keywords=to_tag(pull_value(x$authkeywords$`author-keyword`,"$")),
    date=x$coredata$`prism:coverDate`,
    journal=x$coredata$`prism:publicationName`,
    publisher=x$coredata$`dc:publisher`,
    scopus_cite=as.integer(x$coredata$`citedby-count`),
    pub_type=pub_type,
    auto_content=TRUE,
    auto_data=TRUE
  )
  
  if (!is.null(data$doi) && data$doi %in% cml_pub) {
    data$cml = "publications"
  }
    
  data$redirect = paste0("https://doi.org/", data$doi) 
  
  realauthors = lapply(x$authors$author,function(x) paste(x$`ce:initials`,x$`ce:surname`))
  names(realauthors) = data$authors
  realauthors = lapply(seq_along(realauthors),function(i) realauthors[i])
  data$realauthors = realauthors

  au = sapply(names(realauthors), function(n) paste0("{{< author \"", n, "\" \"", realauthors[[n]],"\" >}}"))

  content = c(
    paste0(au, collapse=", "),
    "",
    "## Abstract",
    x$coredata$`dc:description`
  )
  
  fn = paste0("content/doi/",data$doi,".md")
  
  png = paste0("/img/doi/",data$doi,"/firstpage.png")
  if (file.exists(paste0("static",png))) {
    data$image = png
    data$showonlyimage = TRUE
  }
  update.post(fn, data, content)
  fn
})


ret = lapply(rows(tab), function(x) {
  fn = paste0("content/people/",gsub(" ","-",tolower(x$id)),"/index.md")
  data = list(
    short=x$id,
    title=x$id,
    redirect=FALSE,
    auto_content=TRUE,
    auto_data=TRUE
  )
  if (x$cml != "no") data$cml = c("people",x$cml)
  data$scopus = x$scopus_id
  data$orcid = x$orcid
  content = c("","{{< publist >}}")
  update.post(fn, data, content)
})

